"""Run from repo root with python -m lights.export."""

import numpy as np

from common import Card, report

from .baseline import anomalies
from .evaluate import evaluate
from .prepare import DATA, DATES, FILES, download, land_footprint, read

MISSING = (139, 153, 169)
ALERT = (255, 88, 75)
CREDIT = "NASA Black Marble VNP46A2 v2   •   2017   /   North up   •   Puerto Rico"


def render(values, valid, land):
    from matplotlib import colormaps

    level = np.log1p(np.nan_to_num(values).clip(0, 60)) / np.log(61)
    rgb = colormaps["magma"](level, bytes=True)[:, :, :3].copy()
    rgb[~valid] = (25, 43, 63)
    rgb[~valid & land] = MISSING
    return rgb


def chart(series):
    from matplotlib.figure import Figure
    from PIL import Image

    from common import INK, PAPER, TEAL

    before = [x for x in series[:13] if x is not None]
    after = [x for x in series[13:] if x is not None]
    if min(len(before), len(after)) < 2:
        return
    card = Card(
        3,
        "Puerto Rico   /   San Juan area",
        "A drop in nighttime light",
        "Median radiance by night   •   nW cm⁻² sr⁻¹   •   2017",
    )
    fig = Figure(figsize=(10.8, 6.4), dpi=100, facecolor=PAPER)
    ax = fig.subplots()
    fig.subplots_adjust(left=0.105, right=0.96, top=0.91, bottom=0.14)
    ax.set_facecolor(PAPER)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#D4D8D8")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=14, labelsize=17, colors=INK)
    for dates, points, color in [
        (DATES[:13], series[:13], TEAL),
        (DATES[13:], series[13:], "#C34823"),
    ]:
        ax.scatter(
            dates, [np.nan if x is None else x for x in points], color=color, s=155, zorder=3
        )
    landfall = DATES[13].replace(day=20)
    ax.axvline(landfall, color="#A84522", ls="--", linewidth=2)
    ax.text(
        landfall,
        0.94,
        "Maria landfall  ",
        color="#A84522",
        ha="right",
        transform=ax.get_xaxis_transform(),
        fontsize=18,
    )
    ax.set_xticks(
        [DATES[0], DATES[10], DATES[13].replace(day=10), landfall, DATES[-1]],
        ["Aug 21", "Aug 31", "Sep 10", "Sep 20", "Sep 28"],
    )
    ax.set_ylim(0, max(before + after) * 1.15)
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    canvas = FigureCanvasAgg(fig)
    canvas.draw()
    card.canvas.paste(Image.fromarray(np.asarray(canvas.buffer_rgba())), (0, 245))
    for left, values, label, color in [
        (55, before, "Before", TEAL),
        (570, after, "After", "#C34823"),
    ]:
        card.text(left, 910, f"{label}   /   {len(values)} nights", 32, color, True)
        card.text(left, 973, f"{np.median(values):.1f}", 70, color, True)
    card.text(52, 1105, "Each figure is the median of the plotted nights.", 31)
    card.text(52, 1166, "At least half the area had to pass quality checks.", 31)
    card.save("lights-series", CREDIT)


def main():
    download()
    cube = np.stack([read(DATA / name) for name in FILES])
    land = land_footprint(DATA / name for name in FILES)
    base, recent, covered, eligible, flagged = anomalies(cube[:13], cube[13:])
    stats = evaluate(cube, eligible, flagged)
    stats["baseline_lit"] = int(((np.isfinite(cube[:13]).sum(0) >= 4) & (base >= 5)).sum())
    stats["covered"] = int(covered.sum())
    stats["eligible_with_two_post_nights"] = int(
        (eligible & (np.isfinite(cube[13:]).sum(0) == 2)).sum()
    )
    report("lights", dict(dates=list(map(str, DATES)), **stats))
    card = Card(
        3,
        "Puerto Rico   /   Hurricane Maria",
        "Brightness anomalies",
        "Median radiance   •   Shared log scale, 0–60 nW cm⁻² sr⁻¹",
    )
    card.panel(210, "21 Aug – 2 Sep    /    Before", render(base, covered, land), 296)
    card.panel(561, "24 – 28 Sep    /    After", render(recent, covered, land), 296)
    overlay = render(recent, covered, land)
    overlay[covered] //= 3
    overlay[flagged] = ALERT
    card.panel(912, "Brightness drops", overlay, 296)
    card.key(418, 912, ALERT, "Flagged")
    card.key(628, 912, MISSING, "Insufficient data")
    card.save("carousel/lights", CREDIT)
    card = Card(
        3,
        "Limitations   /   Puerto Rico",
        "Where coverage falls short",
        "Gray marks land with too few usable observations.",
    )
    card.panel(
        245,
        "Before    /    At least 4 clear nights",
        render(base, np.isfinite(cube[:13]).sum(0) >= 4, land),
        325,
    )
    card.panel(
        665,
        "After    /    At least 2 clear nights",
        render(recent, np.isfinite(cube[13:]).sum(0) >= 2, land),
        325,
    )
    card.text(52, 1100, "Only pixels meeting both conditions enter the map.", 32)
    card.text(52, 1160, "A dimmer pixel alone cannot confirm an outage.", 32)
    card.save("lights-coverage", CREDIT)
    chart(stats["san_juan_medians"])


if __name__ == "__main__":
    main()
