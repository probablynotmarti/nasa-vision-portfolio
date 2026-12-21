"""Provenance for originals, predictions, composited slides and diagnostic sheets."""

import csv
import hashlib
import json
import math

from PIL import Image, ImageDraw, ImageOps

from .art import BG, ICE, txt
from .files import COOP, IMAGES, OUT, RAW, REF, ROOT
from .layout import ACC, DIRS, KEYS, RANGES, SLIDES
from .tycho.data import FIRST, LAST, URL

EO = "https://science.nasa.gov/earth/earth-observatory/"
NASARULE = "Educational use with credit, no endorsement or logo. " + REF[13]
ML = "Maskey, Ramachandran, Gurung, Freitag, Ramasubramanian & Miller / NASA IMPACT, Radiant MLHub v1"
CC = "CC BY 4.0. Credit and indicate changes. https://creativecommons.org/licenses/by/4.0/"
LOLA = "NASA GSFC SVS / LRO LOLA, Ernie Wright and Noah Petro"
PAGES = {
    "iss.jpg": (
        REF[0],
        "ISS047-E-99713, Expedition 47. Earth Science and Remote Sensing Unit, NASA Johnson Space Center. https://eol.jsc.nasa.gov/",
        NASARULE + " " + REF[4],
    ),
    "manila.jpg": (REF[1], "NASA Earth Observatory, Jesse Allen / USGS", NASARULE),
    "tokyo.jpg": (
        EO + "heating-up-in-tokyo-148616/",
        "NASA Earth Observatory, Joshua Stevens / USGS",
        NASARULE,
    ),
    "sanjose.jpg": (
        EO + "a-clearer-view-of-silicon-valley-89554/",
        "NASA Earth Observatory, Jesse Allen / USGS",
        NASARULE,
    ),
    "field.png": (
        REF[5],
        "NASA, ESA, CSA, STScI",
        NASARULE + " https://www.stsci.edu/copyright",
    ),
    "features.csv": (REF[6], ML, CC),
    "labels.csv": (REF[6], ML, CC),
    "dart.mp4": (REF[8], "NASA/Johns Hopkins APL", NASARULE + " Use the credited replay only."),
    "tycho.jpg": (REF[12], "NASA Goddard/Arizona State University", NASARULE),
    "ldem_16.tif": (REF[11], LOLA, NASARULE),
    "ldem_64_rows8360-8709.f32": (REF[11], LOLA, NASARULE),
    "resnet18.pth": (
        "https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.resnet18.html",
        "Torchvision ResNet18 IMAGENET1K_V1",
        "Download locally only. No redistribution of weights.",
    ),
}
SOURCE = [
    ["iss.jpg", "manila.jpg", "tokyo.jpg", "sanjose.jpg"],
    ["field.png"],
    ["features.csv", "labels.csv"],
    ["dart.mp4"],
    ["ldem_64_rows8360-8709.f32"],
]
DESCRIPTIONS = [
    "Clockwise ISS rotation, EO crop, assisted RANSAC correspondences and registered overlay. Native landmark residuals.",
    "Local background and watershed crops, cosine retrieval and brightness comparison. See catalog.csv for native boxes.",
    "Storm-grouped regression. Infrared display uses inferno. See split.csv for input IDs and relative seconds.",
    "Replay frames 450–728. 1024 square center crop, contour overlay, 850 context only. Manual polygons at 600, 680, 724.",
    "LOLA rows 8360–8709, columns 10560–11031. Shaded 2.6x display, native-scale mesh and summit profile.",
]
STEPS = [
    ("Mark landmarks", "Fit homography", "Check residuals"),
    ("Find objects", "Encode each crop", "Rank by cosine"),
    ("Infrared image", "Frozen ResNet-18", "Ridge estimate"),
    ("Mask bright pixels", "Follow overlap", "Stop at clipping"),
    ("LOLA elevations", "Triangle mesh", "Summit profile"),
]


def diagram(i):
    from .art import fit

    root = DIRS[i]
    im = Image.new("RGB", (2400, 616), BG)
    names = [
        ["iss", "hero", "landmarks"],
        [
            "hero",
            "crop_%03d" % json.loads((DIRS[1] / "metrics.json").read_text())["query"],
            "neighbors",
        ],
        ["frame_1", "frame_2", "curve"],
        ["frame_460", "check_680", "curve"],
        ["locator", "hero", "profile"],
    ][i]
    for j, (name, caption) in enumerate(zip(names, STEPS[i])):
        x = 30 + 800 * j
        tile = Image.open(root / (name + ".png")).convert("RGBA")
        if i == 2 and j == 0:
            tile = Image.open(RAW / "train/wtz_079.jpg").convert("RGBA")
        if i == 2 and j == 1:
            tile = Image.new("RGBA", (700, 403), BG)
            draw = ImageDraw.Draw(tile)
            for k in range(4):
                x0 = 45 + 150 * k
                draw.rounded_rectangle(
                    (x0, 50 + k * 20, x0 + 110, 305 - k * 20),
                    10,
                    fill=("#663883", "#9f4678", "#ca655a", "#fdac69")[k],
                )
            txt(tile, (350, 360), "512 features", 39, anchor="mm")
        tile.thumbnail((715, 408), Image.Resampling.LANCZOS)
        if max(tile.size) < 405:
            tile = fit(tile, 404, 404)
        im.paste(tile, (x + (715 - tile.width) // 2, 40 + (410 - tile.height) // 2), tile)
        txt(im, (x + 357, 520), caption, 49, ACC[i], anchor="mm")
        if j < 2:
            txt(im, (x + 757, 242), "→", 64, anchor="mm")
    im.save(root / "method.png")


def contact():
    board = Image.new("RGB", (2400, 5600), BG)
    txt(board, (62, 38), "NASA    /    VOLUME 02      +      VISUAL INDEX", 58)
    for i, p in enumerate(sorted(SLIDES.glob("*.png"))):
        board.paste(Image.open(p).resize((308, 385)), (48 + 330 * i, 140))
    board.crop((0, 0, 2400, 561)).save(OUT / "overview.jpg", quality=96)
    y = 570
    for i, root in enumerate(DIRS):
        txt(board, (60, y), root.name.upper(), 38, ACC[i])
        imgs = sorted(root.glob("*.png"), key=lambda p: (p.name != "hero.png", p.name))
        for k, path in enumerate(imgs):
            a = Image.open(path).convert("RGBA")
            a = ImageOps.contain(a, (425, 212), Image.Resampling.LANCZOS)
            x = 55 + 460 * (k % 5)
            t = y + 60 + 277 * (k // 5)
            ImageDraw.Draw(board).rounded_rectangle(
                (x, t, x + 440, t + 216), 10, fill="#1a202a"
            )
            board.paste(a, (x + (440 - a.width) // 2, t + (216 - a.height) // 2), a)
            txt(board, (x + 218, t + 242), path.name, 23, anchor="mm", mono=True)
        y += 100 + math.ceil(len(imgs) / 5) * 277
    txt(board, (60, y), "ORIGINAL FILES    /    additional views", 38, ICE)
    for j, name in enumerate(["tokyo.jpg", "sanjose.jpg", "field.png", "tycho.jpg"]):
        a = ImageOps.contain(Image.open(RAW / name).convert("RGB"), (542, 282))
        x = 54 + 576 * j
        board.paste(a, (x + (542 - a.width) // 2, y + 62 + (282 - a.height) // 2))
        txt(board, (x + 271, y + 372), name, 25, anchor="mm")
    y += 435
    board.crop((0, 0, 2400, y)).save(OUT / "contact.jpg", quality=95)
    # Every sampled infrared source is on this companion sheet. CSV gives exact order.
    names = list(csv.DictReader((DIRS[2] / "split.csv").open()))
    im = Image.new("RGB", (2220, 48 * 109 + 110), BG)
    txt(
        im,
        (35, 22),
        "NASA IMPACT   /   48 storms × 16 original infrared frames   •   split.csv order",
        40,
    )
    for i, row in enumerate(names):
        x = 170 + (i % 16) * 127
        y = 95 + (i // 16) * 109
        if i % 16 == 0:
            txt(
                im,
                (30, y + 38),
                row["Storm ID"],
                34,
                ICE if row["split"] == "test" else "white",
            )
        im.paste(
            Image.open(RAW / "train" / (row["Image ID"] + ".jpg")).resize((104, 104)), (x, y)
        )
    im.save(OUT / "storms.jpg", quality=93)


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main():
    for i in range(5):
        diagram(i)
    contact()
    with (OUT / "assets.csv").open("w") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(
            [
                "repository_path",
                "kind",
                "page",
                "file_url_or_parents",
                "id",
                "credit",
                "reuse",
                "transformation",
                "command",
                "sha256",
            ]
        )

        def emit(p, kind, page, url, uid, credit, rule, op, cmd):
            w.writerow(
                [
                    str(p.relative_to(ROOT)),
                    kind,
                    page,
                    url,
                    uid,
                    credit,
                    rule,
                    op,
                    "python -m vol2." + cmd,
                    digest(p),
                ]
            )

        for path in sorted(RAW.rglob("*")):
            if not path.is_file():
                continue
            key = path.name
            if path.parent.name == "train":
                page, credit, terms = PAGES["features.csv"]
                url = COOP + "train/" + key
                cmd = "preview" if key == "nhe_000.jpg" else "wind.data"
            elif key in PAGES:
                page, credit, terms = PAGES[key]
                url = IMAGES.get(key, URL)
                cmd = "tycho.data" if key.endswith(".f32") else "files"
            else:
                continue
            emit(
                path,
                "input",
                page,
                url,
                url.split("/")[-1],
                credit,
                terms,
                f"Byte range {FIRST}-{LAST} inclusive"
                if cmd == "tycho.data"
                else "Native file, unchanged",
                cmd,
            )

        def meta(keys, col):
            return " | ".join(dict.fromkeys(PAGES[k][col] for k in keys))

        for i, folder in enumerate(DIRS):
            keys = SOURCE[i]
            for p in sorted(folder.iterdir()):
                if not p.is_file() or p.name.startswith("."):
                    continue
                desc = DESCRIPTIONS[i]
                if p.name in ("equation.png", "code.png"):
                    a, b, _, _ = RANGES[i]
                    emit(
                        p,
                        "original layer",
                        f"vol2/{KEYS[i]}/run.py",
                        f"lines {a}-{b}" if p.stem == "code" else "mathematical definition",
                        p.stem,
                        "Project author",
                        "Original annotation",
                        "Transparent typesetting",
                        "layout",
                    )
                    continue
                cmd = "inventory" if p.stem == "method" else KEYS[i] + ".run"
                ids = " | ".join(IMAGES.get(k, URL).split("/")[-1] for k in keys)
                if i == 3 and p.stem.startswith("source_"):
                    emit(
                        p,
                        "reference frame",
                        REF[8],
                        IMAGES["dart.mp4"],
                        p.stem.split("_")[-1],
                        PAGES["dart.mp4"][1],
                        NASARULE,
                        "Decoded full-resolution replay frame without overlays",
                        cmd,
                    )
                    continue
                if i == 2 and p.stem.startswith("frame_"):
                    name = ("wtz_023", "wtz_079", "wtz_111")[int(p.stem[-1]) - 1]
                    emit(
                        p,
                        "derived",
                        REF[6],
                        COOP + "train/" + name + ".jpg",
                        name,
                        ML,
                        CC,
                        "Uniform inferno color mapping from grayscale values 0–255",
                        cmd,
                    )
                    continue
                if i == 2:
                    ids += " | split.csv + wtz_023, wtz_079, wtz_111"
                if i == 1:
                    ids += " | catalog.csv + metrics.json"
                emit(
                    p,
                    "derived",
                    meta(keys, 0),
                    " | ".join(IMAGES.get(k, URL) for k in keys),
                    ids,
                    meta(keys, 1),
                    meta(keys, 2),
                    desc,
                    cmd,
                )
        for p in [*sorted(SLIDES.glob("*.png")), *sorted(OUT.glob("*.jpg"))]:
            k = int(p.name[:2]) - 2 if p.suffix == ".png" else -1
            ids = [k] if 0 <= k < 5 else ([2] if p.name == "storms.jpg" else list(range(5)))
            keys = sum([SOURCE[i] for i in ids], [])
            if p.name in ("sources.jpg", "contact.jpg"):
                keys += ["tycho.jpg"]
            cmd = (
                "layout"
                if p.suffix == ".png"
                else ("preview" if p.name == "sources.jpg" else "inventory")
            )
            emit(
                p,
                "composition",
                meta(keys, 0),
                " | ".join(DIRS[j].name for j in ids),
                p.stem,
                meta(keys, 1),
                meta(keys, 2),
                "Resized panels and typography. Individual credits and IDs on source rows.",
                cmd,
            )


if __name__ == "__main__":
    main()
