"""Run from repo root with python -m lights.export."""

import numpy as np

from common import OUT, Card, report

from .baseline import anomalies
from .evaluate import evaluate
from .prepare import DATA, DATES, FILES, download, read

MISSING = (104, 114, 132)
ALERT = (255, 88, 75)
CREDIT = "NASA Black Marble VNP46A2 v2   •   2017   /   North up   •   Puerto Rico"


def render(values, valid):
    from matplotlib import colormaps

    level = np.log1p(np.nan_to_num(values).clip(0, 60)) / np.log(61)
    rgb = colormaps["magma"](level, bytes=True)[:, :, :3].copy()
    rgb[~valid] = MISSING
    return rgb


def chart(series):
    from matplotlib.figure import Figure

    if sum(x is not None for x in series[:13]) < 2 or sum(x is not None for x in series[13:]) < 2:
        return
    fig = Figure(figsize=(10.8, 7), dpi=100, layout="constrained")
    ax = fig.subplots()
    ax.scatter(DATES, [np.nan if x is None else x for x in series], color="#007876", s=72)
    ax.axvline(DATES[13].replace(day=20), color="#CA5630", ls="--", label="Maria landfall")
    ax.set(
        title="San Juan area   /   Nightly median radiance, 2017",
        ylabel="nW cm⁻² sr⁻¹",
        xlabel="Only sampled dates with ≥50% valid coverage   •   NASA VNP46A2 v2",
    )
    ax.legend()
    fig.savefig(OUT / "lights-series.png")


def main():
    download()
    cube = np.stack([read(DATA / name) for name in FILES])
    base, recent, covered, eligible, flagged = anomalies(cube[:13], cube[13:])
    stats = evaluate(cube, eligible, flagged)
    report("lights", dict(dates=list(map(str, DATES)), **stats))
    card = Card(
        3,
        "Puerto Rico   /   Hurricane Maria",
        "Brightness anomalies",
        "Median radiance   •   Shared log scale, 0–60 nW cm⁻² sr⁻¹",
    )
    card.panel(210, "21 Aug – 2 Sep    /    Before", render(base, covered), 296)
    card.panel(561, "24 – 28 Sep    /    After", render(recent, covered), 296)
    overlay = render(recent, covered)
    overlay[covered] //= 3
    overlay[flagged] = ALERT
    card.panel(912, "Brightness drops", overlay, 296)
    card.key(393, 912, ALERT, "Flagged")
    card.key(628, 912, MISSING, "Insufficient data")
    card.save("carousel/lights", CREDIT)
    card = Card(
        3,
        "Limitations   /   Puerto Rico",
        "Where coverage falls short",
        "Gray includes water, clouds and missing observations.",
    )
    card.panel(
        245,
        "Before    /    At least 4 clear nights",
        render(base, np.isfinite(cube[:13]).sum(0) >= 4),
        325,
    )
    card.panel(
        665,
        "After    /    At least 2 clear nights",
        render(recent, np.isfinite(cube[13:]).sum(0) >= 2),
        325,
    )
    card.text(52, 1100, "Only pixels meeting both conditions enter the map.", 32)
    card.text(52, 1160, "A dimmer pixel alone cannot confirm an outage.", 32)
    card.save("lights-coverage", CREDIT)
    chart(stats["san_juan_medians"])


if __name__ == "__main__":
    main()
