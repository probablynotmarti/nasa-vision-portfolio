"""Run from repo root with python -m flood.export."""

import numpy as np

from common import Card, report

from .baseline import change
from .evaluate import compare
from .prepare import download, hls, reference

CYAN = (0, 230, 238)
MASK = (112, 119, 137)
CREDIT = "NASA HLS S30 v2.0   /   Copernicus Sentinel-2   •   30 m   •   North up"


def rgb(scene):
    reflectance = np.nan_to_num(scene[:3].transpose(1, 2, 0)) / 10000
    return (255 * (reflectance / 0.30).clip(0, 1) ** 0.65).astype("uint8")


def main():
    download()
    scenes, bbox = hls()
    gain, clear = change(*scenes)
    before, after = map(rgb, scenes)
    overlay = (after * 0.62).astype("uint8")
    overlay[gain] = CYAN
    overlay[~clear] = MASK
    card = Card(
        1,
        "Earth   /   Southern Brazil",
        "Where did water spread?",
        "Porto Alegre and the Jacuí delta   •   2024",
    )
    for y, label, pic in zip(
        [218, 568, 918],
        ["21 April    /    Before", "6 May    /    During the flood", "Newly detected water"],
        [before, after, overlay],
    ):
        card.panel(y, label, pic, 294)
    card.key(555, 918, CYAN, "New")
    card.key(740, 918, MASK, "Excluded")
    card.save("carousel/flood", CREDIT)

    crop = np.s_[145:465, 930:1420]
    card = Card(
        1,
        "Detail   /   Southern Brazil",
        "Water near the city",
        "Eastern delta   •   14.7 km across   •   6 May 2024",
    )
    card.panel(245, "Change since 21 April", overlay[crop], 637)
    card.key(52, 970, CYAN, "New water")
    card.key(410, 970, MASK, "Excluded on either date")
    card.text(52, 1055, "The index turned positive here after the rain.", 34)
    card.text(52, 1115, "Pre-existing water stays in the background.", 34)
    card.save("flood-detail", CREDIT)
    first, second = [reference(i, bbox) for i in (1, 2)]
    scores, both, index, opera = compare(gain, clear, first, second)
    report("flood", scores)
    orange, pink = (255, 180, 46), (251, 77, 148)
    diff = (after * 0.46).astype("uint8")
    diff[~clear | (first > 2) | (second > 2)] = MASK
    diff[both], diff[index], diff[opera] = CYAN, orange, pink
    card = Card(
        1,
        "Agreement   /   Southern Brazil",
        "Where the maps differ",
        "Same detail   •   Water gain from 21 April to 6 May",
    )
    card.panel(238, "MNDWI vs. OPERA", diff[crop], 637)
    card.key(52, 955, CYAN, "Both")
    card.key(224, 955, orange, "Index only")
    card.key(478, 955, pink, "OPERA only")
    card.key(781, 955, MASK, "Excluded")
    card.text(52, 1044, "At the edges, a 30 m pixel can mix land and water.", 32)
    card.text(52, 1100, "OPERA includes partial water. A single threshold", 32)
    card.text(52, 1156, "can miss it or flag wet soil instead.", 32)
    card.save("flood-disagreement", "NASA HLS S30 v2.0   /   NASA JPL ARIA & OPERA DSWx-HLS v1")


if __name__ == "__main__":
    main()
