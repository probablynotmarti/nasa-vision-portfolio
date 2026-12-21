"""Shared raster typography and figure export. All positions are output pixels."""

import json
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

from .files import OUT

BG = "#0b1019"
GOLD = "#ffce68"
ICE = "#75f4df"
WHITE = "#f7f8fc"


def folder(name):
    path = OUT / name
    path.mkdir(exist_ok=True, parents=True)
    return path


def report(path, metrics):
    raw = json.dumps(metrics, indent=2, allow_nan=False)
    print(raw)
    (path / "metrics.json").write_text(raw + "\n")


def font(size, bold=True, mono=False):
    stem = "DejaVuSans" + ("Mono" if mono else "") + ("-Bold" if bold else "")
    return ImageFont.truetype(
        str(Path(matplotlib.get_data_path()) / "fonts/ttf" / (stem + ".ttf")), size
    )


def txt(im, xy, s, size, color=WHITE, anchor="lt", bold=True, mono=False):
    ImageDraw.Draw(im).text(xy, s, font=font(size, bold, mono), fill=color, anchor=anchor)


def img(a):
    return a if isinstance(a, Image.Image) else Image.fromarray(a)


def fit(a, w, h):
    return ImageOps.fit(img(a), (w, h), method=Image.Resampling.LANCZOS)


def chart(w=12, h=4):
    from matplotlib.figure import Figure

    f = Figure(figsize=(w, h), dpi=180, facecolor=BG, layout="constrained")
    ax = f.subplots()
    ax.set_facecolor(BG)
    ax.spines[:].set_visible(False)
    ax.tick_params(colors="#c3cbd7", labelsize=13, length=0, pad=9)
    ax.grid(axis="y", color="#303644")
    ax.set_axisbelow(True)
    return f, ax
