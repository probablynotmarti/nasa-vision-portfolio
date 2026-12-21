"""Render the same verified files as independent layers and portrait compositions."""

import textwrap
from io import BytesIO
from pathlib import Path

import numpy as np
from matplotlib.mathtext import math_to_image
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.styles import get_style_by_name

from .art import GOLD, fit, font
from .files import HERE, OUT

KEYS = ["manila", "webb", "wind", "dart", "tycho"]
DIRS = [OUT / f"{i + 1:02d}-{key}" for i, key in enumerate(KEYS)]
SLIDES = OUT / "slides"
EQS = [
    r"x' \sim Hx",
    r"\cos\theta=\frac{\mathbf{a}\cdot\mathbf{b}}{\|\mathbf{a}\|\,\|\mathbf{b}\|}",
    r"\mathrm{RMSE}=\sqrt{\frac{1}{n}\sum_i(\hat y_i-y_i)^2}",
    r"f=\frac{N_{\mathrm{mask}}}{N_{\mathrm{image}}}",
    r"\Delta h=h_{\mathrm{peak}}-h_{\mathrm{floor}}",
]
RANGES = [
    (66, 69, 65, 74),
    (44, 47, 43, 57),
    (20, 23, 12, 25),
    (72, 77, 65, 78),
    (15, 18, 12, 26),
]
TITLES = [
    "GeoGuessr from Space",
    "Google Lens for Galaxies",
    "Hurricane Wind Estimator",
    "Tracking an Asteroid’s Close-Up",
    "Rebuild a Moon Crater in 3D",
]
COPY = [
    "Can you line up two views of Manila taken two years apart? I marked landmarks by hand, then used Python to align the bay and the Pasig River.",
    "Pick a curved streak in Webb’s first deep field. I searched 508 crops for similar shapes. One hit was a bright oval without a clear arc.",
    "Can one infrared image tell you how fast the wind is blowing? I tested my model on 10 unseen storms. It underestimated this one at its peak.",
    "Watch Dimorphos fill the frame as DART gets closer. I stopped measuring when the outline hit the edge. The last shot shows the surface.",
    "How high is Tycho’s central peak? I turned NASA elevation data into a 3D mesh. My profile puts the summit 2.19 km above the floor.",
]
SKILLS = [
    "Feature matching · RANSAC · Perspective transforms",
    "Segmentation · Embeddings · Similarity search",
    "CNNs · Regression · Grouped validation",
    "Video processing · Contours · Object tracking",
    "Height maps · 3D geometry · Scientific visualization",
]
ACC = ["#78ecd4", "#fed171", "#ffad86", "#ff995f", "#fbd990"]


def layer(i):
    root = DIRS[i]
    buf = BytesIO()
    math_to_image("$" + EQS[i] + "$", buf, format="png", dpi=760, color="black")
    paper = Image.open(buf).convert("L")
    alpha = paper.point(lambda n: 255 - n)
    eq = Image.new("RGBA", paper.size, "white")
    eq.putalpha(alpha)
    eq.crop(eq.getbbox()).save(root / "equation.png")
    a, b, _, _ = RANGES[i]
    src = textwrap.dedent(
        "\n".join((HERE / KEYS[i] / "run.py").read_text().splitlines()[a - 1 : b])
    )
    code = Image.new("RGBA", (4800, 650))
    d = ImageDraw.Draw(code)
    style = get_style_by_name("github-dark")
    face = font(54, False, True)
    x = y = 6
    for token, s in lex(src, PythonLexer()):
        color = "#" + (style.style_for_token(token)["color"] or "dfe6f1")
        for j, part in enumerate(s.split("\n")):
            if j:
                x, y = 6, y + 77
            d.text((x, y), part, font=face, fill=color, anchor="la")
            x += face.getlength(part)
    code.crop(code.getbbox()).save(root / "code.png")


def face(n):
    path = Path("/System/Library/Fonts/HelveticaNeue.ttc")
    return ImageFont.truetype(str(path), n, index=1) if path.exists() else font(n)


def label(im, x, y, s, size=40, c="white", center=False, maxw=930):
    while face(size).getlength(s) > maxw:
        size -= 1
    ImageDraw.Draw(im).text(
        (x, y), s, font=face(size), fill=c, anchor="mt" if center else "lt", stroke_width=0
    )


def backdrop(i):
    # Neutral studio texture. No creator or stock imagery.
    y, x = np.mgrid[:1350, :1080]
    v = np.exp(-((x - 175) ** 2 + (y - 325) ** 2) / 510000)
    grain = np.random.default_rng(10 + i).normal(0, 1.85, x.shape)
    rgb = np.array([10, 12, 17]) + np.stack([grain] * 3, -1) + v[:, :, None] * [18, 20, 23]
    return Image.fromarray(rgb.clip(0, 255).astype("uint8")).convert("RGBA")


def place(bg, im, x, y, w, h=None, r=24, shadow=True, alpha=1, angle=0):
    if isinstance(im, Path):
        im = Image.open(im)
    im = im.convert("RGBA")
    if h:
        im = fit(im, w, h)
    else:
        im = im.resize((w, round(w * im.height / im.width)), Image.Resampling.LANCZOS)
    if r:
        mask = Image.new("L", im.size)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
        im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", im.size), mask))
    if alpha != 1:
        im.putalpha(im.getchannel("A").point(lambda n: int(n * alpha)))
    if angle:
        im = im.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    if shadow:
        sh = Image.new("RGBA", bg.size)
        sh.paste(
            (0, 0, 0, 190),
            (x + 3, y + 14, x + 3 + im.width, y + 14 + im.height),
            im.getchannel("A"),
        )
        bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(17)))
    bg.alpha_composite(im, (x, y))


def mark(bg, x, y, s, color):
    width = int(face(27).getlength(s)) + 38
    ImageDraw.Draw(bg).rounded_rectangle((x, y, x + width, y + 46), 12, fill="#090c12")
    label(bg, x + 18, y + 11, s, 27, color)


def write(bg, i):
    root = DIRS[i]
    for name, anchor in [("code", 0), ("equation", 1)]:
        a = Image.open(root / (name + ".png"))
        w = min([505, 355][anchor], int(102 * a.width / a.height))
        x = 58 if (anchor + i) % 2 == 0 else 1022 - w
        place(bg, a, x, 80 - int(w * a.height / a.width / 2), w, r=0, shadow=False, alpha=0.79)
    label(bg, 540, 159, f"{i + 1}. " + TITLES[i], 62, center=True)
    words = COPY[i].split()
    lines = [""]
    for word in words:
        s = (lines[-1] + " " + word).strip()
        if face(42).getlength(s) > 920:
            lines.append(word)
        else:
            lines[-1] = s
    assert len(lines) <= 5, lines
    for j, line in enumerate(lines):
        label(bg, 80, 920 + j * 48, line, 42)
    label(bg, 540, 1172, "Skills   ·   " + SKILLS[i], 35, ACC[i], True, 920)
    bg.convert("RGB").save(SLIDES / f"{i + 2:02d}-{KEYS[i]}.png")


def project(i):
    root = DIRS[i]
    layer(i)
    bg = backdrop(i)
    if i == 0:
        place(bg, root / "hero.png", 76, 249, 870)
        place(bg, root / "alignment.png", 697, 679, 310)
        mark(bg, 80, 838, "ASSISTED ALIGNMENT", ACC[i])
    elif i == 1:
        place(bg, root / "hero.png", 78, 239, 910)
        place(bg, root / "neighbors.png", 57, 657, 966, r=17)
    elif i == 2:
        place(bg, root / "hero.png", 57, 240, 966)
        place(bg, root / "curve.png", 147, 557, 786)
    elif i == 3:
        place(bg, root / "hero.png", 57, 254, 966)
        place(bg, root / "curve.png", 113, 594, 854)
    else:
        place(bg, root / "hero.png", 48, 239, 984, r=0)
        place(bg, root / "locator.png", 62, 622, 246)
        place(bg, root / "profile.png", 314, 602, 706)
        mark(bg, 80, 256, "2.6× VERTICAL SCALE", ACC[i])
    write(bg, i)


def cover():
    bg = backdrop(5)
    a, b, c, _, e = DIRS
    place(bg, a / "hero.png", 55, 110, 636, angle=3)
    place(bg, c / "frame_2.png", 662, 192, 357, angle=-5)
    place(bg, b / "neighbors.png", 95, 464, 846, angle=-2)
    place(bg, e / "hero.png", 448, 619, 561, r=0)
    for i, x, y, w in [(1, 738, 68, 200), (0, 88, 760, 183), (4, 722, 1172, 255)]:
        place(bg, DIRS[i] / "equation.png", x, y, w, r=0, shadow=False, alpha=0.76)
    label(bg, 83, 888, "Python     /     OpenCV     /     PyTorch", 33, "#9ce9e0")
    label(bg, 78, 969, "5 COMPUTER VISION", 88)
    label(bg, 78, 1061, "PROJECTS", 92)
    label(bg, 81, 1171, "using real NASA data", 59, GOLD)
    bg.convert("RGB").save(SLIDES / "01-cover.png")


def close():
    bg = backdrop(6)
    label(bg, 540, 298, "Which one should I", 74, center=True)
    label(bg, 540, 386, "break down on video?", 74, center=True)
    label(bg, 540, 514, "Follow for more computer vision projects", 47, GOLD, True)
    for i, (x, y, w) in enumerate(
        [(76, 654, 430), (529, 654, 475), (76, 960, 292), (394, 960, 292), (712, 960, 292)]
    ):
        h = 275 if i < 2 else 225
        if i == 2:
            art = Image.open(DIRS[i] / "frame_2.png")
        elif i == 3:
            art = Image.open(DIRS[i] / "frame_724.png")
        else:
            art = Image.open(DIRS[i] / "hero.png")
        place(bg, art, x, y, w, h)
        mark(bg, x + 10, y + 10, "0" + str(i + 1), ACC[i])
    bg.convert("RGB").save(SLIDES / "07-close.png")


def main():
    SLIDES.mkdir(parents=True, exist_ok=True)
    for i in range(5):
        project(i)
    cover()
    close()


if __name__ == "__main__":
    main()
