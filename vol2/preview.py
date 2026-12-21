"""A first look at the source material before modeling."""

from pathlib import Path

import cv2
import matplotlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

from .files import COOP, OUT, RAW, fetch, get


def sheet():
    OUT.mkdir(parents=True, exist_ok=True)
    fetch(["iss.jpg", "manila.jpg", "field.png", "tycho.jpg", "dart.mp4"])
    get("train/nhe_000.jpg", COOP + "train/nhe_000.jpg")
    cap = cv2.VideoCapture(str(RAW / "dart.mp4"))
    cap.set(1, 750)
    frame = Image.fromarray(cap.read()[1][:, :, ::-1])
    paper = Image.new("RGB", (1536, 960), "#10151c")
    d = ImageDraw.Draw(paper)
    font = lambda n: ImageFont.truetype(
        str(Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSans.ttf"), n
    )
    d.text(
        (40, 26),
        "01 — 05     /     ORIGINAL OBSERVATIONS     •     SOURCE PREVIEWS",
        font=font(29),
    )
    for i, (f, label) in enumerate(
        zip(
            ["iss.jpg", "manila.jpg", "field.png", "train/nhe_000.jpg", None, "tycho.jpg"],
            [
                "ISS047-E-99713     /     NASA JSC",
                "Manila 2014     /     NASA EO, USGS",
                "SMACS 0723     /     NASA ESA CSA STScI",
                "nhe_000     /     NASA IMPACT",
                "DART 750     /     NASA, Johns Hopkins APL",
                "Tycho     /     NASA GSFC, ASU",
            ],
        )
    ):
        im = Image.open(RAW / f).convert("RGB") if f else frame
        x = 38 + 495 * (i % 3)
        y = 96 + i // 3 * 430
        paper.paste(ImageOps.fit(im, (466, 346)), (x, y))
        d.text((x, y + 360), label, font=font(20))
    paper.save(OUT / "sources.jpg", quality=94)


if __name__ == "__main__":
    sheet()
