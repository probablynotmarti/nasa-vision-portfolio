"""Appearance search within a single NASA display composite."""

import csv

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage.segmentation import watershed

from ..art import BG, GOLD, fit, folder, report, txt
from ..files import get


def detect(pic):
    gray = cv2.cvtColor(np.asarray(pic), cv2.COLOR_RGB2GRAY).astype("float32")
    signal = cv2.GaussianBlur(gray, (7, 7), 1.6) - cv2.GaussianBlur(gray, (101, 101), 20)
    mask = signal > 18
    components, n = ndi.label(mask)
    peaks = (signal == ndi.maximum_filter(signal, size=101)) & mask
    # Preserve faint islands even when a brighter neighbor wins the wide local filter.
    unseeded = np.setdiff1d(np.arange(1, n + 1), np.unique(components[peaks]))
    for y, x in ndi.maximum_position(signal, components, unseeded):
        peaks[y, x] = True
    markers, _ = ndi.label(peaks)
    labels = watershed(-signal, markers, mask=components > 0)
    boxes = []
    for i, sl in enumerate(ndi.find_objects(labels), 1):
        if sl is None:
            continue
        y, x = sl
        length = max(y.stop - y.start, x.stop - x.start)
        area = (labels[sl] == i).sum()
        if not 26 <= length <= 330 or area < 220:
            continue
        half = int(max(60, length * 0.76))
        u, v = (x.start + x.stop) // 2, (y.start + y.stop) // 2
        if u - half >= 0 and v - half >= 0 and u + half <= pic.width and v + half <= pic.height:
            boxes.append((u - half, v - half, u + half, v + half))
    return np.array(boxes), n


def ranking(features, q, boxes):
    norms = np.linalg.norm(features, axis=1, keepdims=True)
    unit = features / np.maximum(norms, 1e-8)
    scores = unit @ unit[q]
    order = separate(np.argsort(-scores), boxes, q)
    return order, scores, unit


def separate(order, boxes, q):
    chosen = [q]
    for i in order:
        a = boxes[chosen]
        b = boxes[i]
        if np.any((a[:, 0] < b[2]) & (a[:, 2] > b[0]) & (a[:, 1] < b[3]) & (a[:, 3] > b[1])):
            continue
        chosen.append(int(i))
        if len(chosen) == 5:
            break
    return chosen[1:]


def strip(out, pic, boxes, q, ids, title, name):
    im = Image.new("RGB", (2560, 674), BG)
    for j, i in enumerate([q, *ids]):
        x = 20 + 508 * j
        im.paste(fit(pic.crop(tuple(boxes[i])), 486, 486), (x, 92))
        txt(im, (x + 243, 610), f"#{i:03d}", 39, anchor="mm", mono=True)
    txt(im, (24, 26), "QUERY", 41, GOLD)
    txt(im, (528, 26), title, 41)
    ImageDraw.Draw(im).rectangle((20, 92, 505, 577), outline=GOLD, width=7)
    im.save(out / (name + ".png"))


def main():
    from ..encoder import embed

    out = folder("02-webb")
    pic = Image.open(get("field.png")).convert("RGB")
    assert pic.size == (4537, 4630)
    boxes, n = detect(pic)
    centers = (boxes[:, :2] + boxes[:, 2:]) / 2
    q = int(np.argmin(np.linalg.norm(centers - [2720, 1220], axis=1)))
    tiles = np.stack([np.array(fit(pic.crop(tuple(b)), 224, 224)) for b in boxes])
    print("candidates", len(boxes), q, boxes[q], flush=True)
    tests = np.linspace(0, len(tiles) - 1, 12, dtype=int)
    features = embed(np.concatenate([tiles, np.rot90(tiles[tests], axes=(1, 2))]))
    order, scores, unit = ranking(features[: -len(tests)], q, boxes)
    rotated = features[-len(tests) :]
    ranks = np.argsort(-(rotated @ unit.T), axis=1)
    hits = [int(np.flatnonzero(row == i)[0]) + 1 for row, i in zip(ranks, tests)]
    bright = tiles.mean((1, 2, 3))
    baseline = separate(np.argsort(abs(bright - bright[q])), boxes, q)
    with (out / "catalog.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "left", "top", "right", "bottom", "mean_rgb", "cosine"])
        for i, b in enumerate(boxes):
            w.writerow([i, *b, bright[i], scores[i]])
    report(
        out,
        dict(
            components=n,
            crops=len(boxes),
            query=q,
            neighbors=order,
            cosines=scores[order].tolist(),
            brightness_neighbors=baseline,
            rotation_ids=tests.tolist(),
            rotation_ranks=hits,
            top1=hits.count(1),
            top5=sum(x <= 5 for x in hits),
        ),
    )
    worst = int(np.argmax(hits))
    failure = Image.new("RGB", (1260, 530), BG)
    for j, idx in enumerate([tests[worst], ranks[worst, 0], tests[worst]]):
        tile = pic.crop(tuple(boxes[idx]))
        if j == 0:
            tile = tile.transpose(Image.Transpose.ROTATE_90)
        failure.paste(fit(tile, 400, 400), (10 + 420 * j, 10))
        txt(
            failure,
            (210 + 420 * j, 465),
            ["ROTATED", "TOP HIT", "ORIGINAL"][j],
            32,
            anchor="mm",
        )
    failure.save(out / "rotation.png")
    strip(out, pic, boxes, q, order, "VISUALLY SIMILAR", "neighbors")
    strip(out, pic, boxes, q, baseline, "CLOSEST MEAN BRIGHTNESS", "brightness")
    for i in set([q] + order + baseline):
        pic.crop(tuple(boxes[i])).save(out / f"crop_{i:03d}.png")
    rect = (1460, 560, 3460, 1740)
    zoom = pic.crop(rect)
    l, t, r, b = boxes[q] - np.array([1460, 560] * 2)
    d = ImageDraw.Draw(zoom)
    d.rectangle((l, t, r, b), outline=GOLD, width=6)
    d.line([(r, t), (1480, 140), (1510, 140)], fill=GOLD, width=4)
    zoom.paste(fit(pic.crop(tuple(boxes[q])), 420, 420), (1510, 60))
    d.rectangle((1510, 60, 1930, 480), outline=GOLD, width=6)
    zoom.save(out / "hero.png")


if __name__ == "__main__":
    main()
