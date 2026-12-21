"""Uniform coverage in sequence order, independent of wind labels."""

import csv
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from ..files import COOP, fetch, get


def sample():
    features, labels = fetch(["features.csv", "labels.csv"])
    groups = defaultdict(list)
    with features.open() as f:
        for row in csv.DictReader(f):
            groups[row["Storm ID"]].append(row)
    with labels.open() as f:
        speeds = {row["Image ID"]: int(row["Wind Speed"]) for row in csv.DictReader(f)}
    storms = np.random.default_rng(42).choice(
        sorted(k for k, v in groups.items() if len(v) >= 80), 48, replace=False
    )
    selected = []
    for name in sorted(storms):
        rows = sorted(groups[name], key=lambda r: int(r["Relative Time"]))
        for j in np.linspace(0, len(rows) - 1, 16, dtype=int):
            row = rows[j].copy()
            row["Wind Speed"] = speeds[row["Image ID"]]
            selected.append(row)
    return selected


def download():
    names = ["train/" + r["Image ID"] + ".jpg" for r in sample()]
    with ThreadPoolExecutor(8) as pool:
        return list(pool.map(lambda n: get(n, COOP + n), names))


if __name__ == "__main__":
    print(len(download()))
