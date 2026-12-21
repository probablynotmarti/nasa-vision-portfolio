"""Track only the sunlit footprint in a fixed 1024-square replay crop."""

import csv

import cv2
import numpy as np
from PIL import Image

from ..art import BG, chart, folder, report, txt
from ..files import get

# Hand-traced polygons on 360 px previews without algorithm overlays.
POLYGONS = {
    600: [
        [159, 177],
        [163, 168],
        [178, 161],
        [194, 163],
        [200, 173],
        [199, 187],
        [188, 200],
        [176, 206],
        [160, 200],
    ],
    680: [
        [130, 164],
        [138, 156],
        [162, 139],
        [207, 137],
        [220, 160],
        [219, 187],
        [203, 210],
        [179, 234],
        [158, 231],
        [132, 211],
    ],
    724: [
        [54, 192],
        [88, 121],
        [124, 80],
        [215, 64],
        [260, 63],
        [289, 115],
        [296, 175],
        [265, 240],
        [235, 280],
        [168, 323],
        [115, 298],
        [60, 260],
    ],
}
AMBER = "#ff9854"


def iou(a, b):
    return float(np.count_nonzero(a & b) / np.count_nonzero(a | b))


def track(gray, previous):
    mask = cv2.morphologyEx(
        (gray >= 32).astype("uint8"), cv2.MORPH_CLOSE, np.ones((9, 9), "uint8")
    )
    contours = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
    options = []
    for c in contours:
        if cv2.contourArea(c) < 80:
            continue
        region = cv2.drawContours(np.zeros_like(mask), [c], -1, 1, -1)
        options.append((iou(previous, region), region, c))
    if not options:
        return None, "lost"
    score, selected, contour = max(options, key=lambda t: t[0])
    if score < 0.08:
        return None, "lost"
    x, y, w, h = cv2.boundingRect(contour)
    if min(x, y, gray.shape[1] - x - w, gray.shape[0] - y - h) <= 2:
        return None, "clipped"
    return selected, "ok"


def main():
    out = folder("04-dart")
    cap = cv2.VideoCapture(str(get("dart.mp4")))
    cap.set(1, 450)
    previous = np.zeros((1024, 1024), "uint8")
    cv2.circle(previous, (512, 512), 45, 1, -1)
    scores = {}
    series = []
    detail = {}
    reason = "end"
    for k in range(450, 851):
        ok, full = cap.read()
        if not ok:
            raise IOError(f"No replay frame {k}")
        frame = full[28:1052, 448:1472]
        if k in (460, 724, 850):
            Image.fromarray(full[:, :, ::-1]).save(out / f"source_{k}.png")
        if k == 850:
            detail[k] = frame.copy()
        if reason in ("lost", "clipped"):
            continue
        selected, reason = track(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), previous)
        if selected is None:
            stop = k
            continue
        series.append((k, selected.mean()))
        previous = selected
        if k in POLYGONS:
            pts = np.rint(np.float32(POLYGONS[k]) * 1024 / 360).astype("int32")
            manual = cv2.fillPoly(np.zeros_like(selected), [pts], 1)
            scores[k] = iou(manual, selected)
            comparison = frame.copy()
            cv2.polylines(comparison, [pts], True, (195, 255, 50), 3)
            cv2.drawContours(
                comparison,
                cv2.findContours(selected, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0],
                -1,
                (40, 140, 255),
                3,
            )
            Image.fromarray(comparison[:, :, ::-1]).save(out / f"check_{k}.png")
        if k in (460, 724):
            cv2.drawContours(
                frame,
                cv2.findContours(selected, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0],
                -1,
                (50, 143, 255),
                5,
            )
            detail[k] = frame.copy()
    cap.release()
    if len(scores) != 3 or reason != "clipped":
        raise ValueError(f"Review tracker: {reason}, {len(series)}")
    with (out / "area.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["frame", "visible_fraction"])
        writer.writerows(series)
    report(
        out,
        dict(
            first=series[0],
            last=series[-1],
            stop=stop,
            reason=reason,
            iou=scores,
            mean_iou=float(np.mean(list(scores.values()))),
        ),
    )
    hero = Image.new("RGB", (3132, 1140), BG)
    for j, (k, frame) in enumerate(detail.items()):
        pic = Image.fromarray(frame[:, :, ::-1])
        pic.save(out / f"frame_{k}.png")
        hero.paste(pic, (1044 * j + 10, 0))
        txt(
            hero,
            (1044 * j + 522, 1080),
            f"{k}   /   " + ["MOONLET", "SILHOUETTE", "CONTEXT ONLY"][j],
            49,
            anchor="mm",
        )
    hero.save(out / "hero.png")
    fig, ax = chart(11, 4)
    x, y = np.array(series).T
    ax.plot(x, 100 * y, color=AMBER, lw=3)
    ax.fill_between(x, 100 * y, alpha=0.12, color=AMBER)
    ax.scatter(x[-1], 100 * y[-1], color=AMBER, s=75)
    ax.set_xlim(450, 760)
    ax.set_ylim(0, y.max() * 115)
    ax.set_xlabel("Replay frame", color="white", fontsize=15)
    ax.set_ylabel("Visible area (%)", color="white", fontsize=15)
    ax.text(
        0.04,
        0.83,
        f"Outline clipped at frame {stop}",
        color=AMBER,
        transform=ax.transAxes,
        fontsize=16,
    )
    fig.savefig(out / "curve.png")


if __name__ == "__main__":
    main()
