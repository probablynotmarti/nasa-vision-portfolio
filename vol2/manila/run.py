"""Search a closed coastal gallery and validate alignment independently."""

import cv2
import numpy as np

from ..files import fetch


def sift(pic, width):
    scale = width / pic.shape[1]
    small = cv2.resize(pic, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    gray = cv2.createCLAHE(3, (12, 12)).apply(cv2.cvtColor(small, cv2.COLOR_RGB2GRAY))
    k, d = cv2.SIFT_create(nfeatures=11000, contrastThreshold=0.018).detectAndCompute(
        gray, None
    )
    return np.float32([p.pt for p in k]) / scale, np.sqrt(d / (d.sum(1, keepdims=True) + 1e-9))


def match(q, ref):
    xy, desc = q
    uv, bank = ref
    pairs = cv2.FlannBasedMatcher(dict(algorithm=1, trees=5), dict(checks=96)).knnMatch(
        desc, bank, k=2
    )
    keep = [m for m, n in pairs if m.distance < 0.8 * n.distance]
    a = xy[[m.queryIdx for m in keep]]
    b = uv[[m.trainIdx for m in keep]]
    if len(a) < 4:
        return None
    H, mask = cv2.findHomography(a, b, cv2.RANSAC, 10, maxIters=10000)
    if H is None:
        return None
    return H, a[mask.ravel() == 1], b[mask.ravel() == 1]


def inputs():
    names = ["iss", "manila", "tokyo", "sanjose"]
    pics = [cv2.imread(str(f))[:, :, ::-1] for f in fetch([n + ".jpg" for n in names])]
    return np.rot90(pics[0], -1).copy(), dict(zip(names[1:], pics[1:]))


# Points read manually on rotated 820x1232 ISS and 976x1184 EO crop.
# EO crop starts at native (2800,1780) and is displayed at 80%.
CONTROL = np.float32(
    [
        [230, 46, 184, 336],
        [308, 215, 315, 465],
        [240, 385, 276, 638],
        [122, 660, 205, 926],
        [305, 705, 434, 930],
        [574, 690, 747, 846],
        [642, 735, 840, 875],
        [105, 775, 228, 1040],
        [406, 438, 486, 650],
        [280, 280, 274, 530],
        [295, 560, 377, 800],
    ]
)
# Breakwater tip, reclamation corner, runway crossing, lower peninsula tip.
CHECK = np.float32(
    [[265, 406, 304, 653], [267, 660, 364, 896], [363, 681, 483, 901], [118, 705, 207, 976]]
)


def assisted():
    src = CONTROL[:, :2]
    dst = CONTROL[:, 2:]
    H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 16)
    keep = mask.ravel().astype(bool)
    if keep.sum() < 8:
        raise ValueError("Control point consensus too small")
    predicted = cv2.perspectiveTransform(CHECK[None, :, :2], H)[0]
    errors = np.linalg.norm(predicted - CHECK[:, 2:], axis=1) / 0.8
    return H, keep, errors


def candidate(result, shape, size):
    if result is None:
        return 0, 0
    H, src, dst = result
    h, w = shape[:2]
    rect = np.float32([[[0, 0], [w, 0], [w, h], [0, h]]])
    mapped = cv2.perspectiveTransform(rect, H)[0]
    area = cv2.contourArea(mapped, oriented=True)
    edges = np.linalg.norm(mapped - np.roll(mapped, 1, axis=0), axis=1)
    cells = np.unique(np.floor(src / [w, h] * 4), axis=0)
    if (
        len(src) < 12
        or len(cells) < 5
        or not cv2.isContourConvex(mapped)
        or not 0.005 * np.prod(size[:2]) < area < np.prod(size[:2])
        or edges.max() > 5 * edges.min()
    ):
        return len(src), 0
    return len(src), len(cells) * len(src)


def main():
    from ..art import BG, GOLD, ICE, Image, ImageDraw, folder, img, report, txt

    out = folder("01-manila")
    cv2.setRNGSeed(42)
    q, refs = inputs()
    qs = [sift(q, w) for w in [650, 1000]]
    audit = {}
    for n, p in refs.items():
        gallery = sift(p, 2200)
        audit[n] = [candidate(match(f, gallery), q.shape, p.shape) for f in qs]
    ranking = sorted(
        [
            (max(v for _, v in trials), name)
            for name, trials in audit.items()
            if any(v > 0 for _, v in trials)
        ],
        reverse=True,
    )
    if ranking:
        raise RuntimeError("New automatic consensus. Inspect before using the assisted export.")
    H, keep, errors = assisted()
    report(
        out,
        dict(
            mode="assisted alignment",
            raw_inliers_and_valid_score=audit,
            fit_count=int(keep.sum()),
            held_out_landsat_px=errors.tolist(),
            median_px=float(np.median(errors)),
            H=H.tolist(),
        ),
    )
    from ..art import chart

    fig, ax = chart(9, 4)
    ax.barh(["Breakwater", "Bay corner", "Runway", "Peninsula"], errors, color=ICE, height=0.45)
    for i, error in enumerate(errors):
        ax.text(error + 0.35, i, f"{error:.1f}", color="white", va="center", size=14)
    ax.set_xlim(0, errors.max() + 3)
    ax.set_xlabel("Held-out landmark error (Landsat pixels)", color="white", fontsize=14)
    fig.savefig(out / "landmarks.png")
    a = cv2.resize(q, (1640, 2464), interpolation=cv2.INTER_AREA)
    b = cv2.resize(refs["manila"][1780:3260, 2800:4020], (1952, 2368))
    # Exact crops of the coordinate grids above.
    left = a[0:1700, :1450]
    right = b[460:2160, 270:1720]
    im = Image.new("RGB", (2940, 1830), BG)
    for x, data, title in [
        (0, left, "ISS   /   MAY 2016"),
        (1490, right, "LANDSAT 8   /   FEB 2014"),
    ]:
        im.paste(img(data), (x, 130))
        txt(im, (x + 34, 39), title, 51)
    d = ImageDraw.Draw(im, "RGBA")
    for i, (x, y, u, v) in enumerate(CONTROL[keep]):
        endpoints = [(int(x * 2), int(y * 2 + 130)), (int(1220 + 2 * u), int(2 * v - 330))]
        color = ICE if i % 2 else GOLD
        d.line(endpoints, fill=(0, 0, 0, 140), width=8)
        d.line(endpoints, fill=color, width=4)
        for xx, yy in endpoints:
            d.ellipse(
                (xx - 13, yy - 13, xx + 13, yy + 13), fill=color, outline="black", width=3
            )
    im.save(out / "hero.png")
    warp = cv2.warpPerspective(a, np.diag([2, 2, 1]) @ H @ np.diag([0.5, 0.5, 1]), (1952, 2368))
    blend = cv2.addWeighted(warp, 0.52, b, 0.48, 0)
    img(blend[945:1805, 320:1600]).save(out / "alignment.png")
    for label, data in [("iss", left), ("landsat", right)]:
        img(data).save(out / (label + ".png"))


if __name__ == "__main__":
    main()
