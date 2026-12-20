"""Run from repo root with python -m mars.export."""

import csv

import numpy as np

from common import OUT, Card, report

from .evaluate import CLASSES, confusion, scores
from .prepare import subset
from .train import predict, train


def export(rows, predictions, matrices):
    from PIL import Image, ImageOps

    colors = [(215, 104, 59), (69, 163, 177), (255, 215, 93), (182, 117, 231)]
    # Illustrations selected after scoring. Neither changes the fitted model.
    for i, name, title in [
        (2, "carousel/mars", "Reading the terrain"),
        (13, "mars-failure", "When the model slips"),
    ]:
        files, image, mask = rows[i]
        pred = predictions[i]
        card = Card(2, "Mars   /   Curiosity", title, "AI4MARS   •   " + files[0].split("EDR")[0])
        card.text(52, 220, "Rover image", 30, bold=True)
        card.canvas.paste(
            ImageOps.autocontrast(Image.fromarray(image), cutoff=1).resize((454, 454)), (60, 265)
        )
        for j, label in enumerate(CLASSES):
            card.key(566, 268 + j * 58, colors[j], label)
        card.key(566, 500, (59, 63, 69), "Ignored")
        card.text(566, 580, "This frame only", 28)
        accuracy = np.trace(matrices[i]) / matrices[i].sum()
        card.text(566, 631, f"{accuracy:.1%}", 64, bold=True)
        card.text(566, 706, "of labeled pixels matched", 27)
        for x, label, ids in [(52, "Expert annotation", mask), (558, "Model prediction", pred)]:
            card.text(x, 745, label, 29, bold=True)
            pic = np.repeat((image * 0.38)[:, :, None], 3, axis=2)
            for k, color in enumerate(colors):
                region = (ids == k) & (mask < 4)
                pic[region] = 0.82 * np.array(color) + 0.18 * image[region, None]
            card.canvas.paste(Image.fromarray(pic.astype("uint8")).resize((454, 454)), (x + 8, 790))
        card.save(name, "NASA/JPL-Caltech   •   AI4MARS   /   Expert test sample   •   One frame")


def main():
    training = subset("train", 100)
    heldout = subset("test_min2", 24)
    all_rows = training + heldout
    if len({f[0] for f, _, _ in all_rows}) != len(all_rows):
        raise ValueError("Duplicate source image across samples")
    model = train(training)
    with (OUT / "mars-files.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["split", "image", "label", "rover", "range"])
        for split, rows in [("train", training), ("test_min2", heldout)]:
            writer.writerows([[split, *paths] for paths, _, _ in rows])
    predictions = [predict(model, image) for _, image, _ in heldout]
    matrices = [confusion(row[2], p) for row, p in zip(heldout, predictions)]
    stats = scores(np.sum(matrices, axis=0))
    stats.update(
        train=len(training),
        test_min2=len(heldout),
        examples={r[0][0]: scores(m)["mean_iou"] for r, m in zip(heldout, matrices)},
    )
    report("mars", stats)
    export(heldout, predictions, matrices)


if __name__ == "__main__":
    main()
