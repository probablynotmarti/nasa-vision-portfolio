"""Small, cached public downloads and shared figure styles."""

from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
(OUT / "carousel").mkdir(exist_ok=True, parents=True)


def get(url, **kwargs):
    with requests.Session() as session:
        session.mount(
            "https://",
            HTTPAdapter(
                max_retries=Retry(
                    total=4, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504]
                )
            ),
        )
        response = session.get(url, timeout=90, **kwargs)
        if not response.ok:
            raise RuntimeError(f"HTTP {response.status_code} from {url.split('?')[0]}")
        return response


def report(name, scores):
    import json

    text = json.dumps(scores, indent=2, allow_nan=False)
    (OUT / f"{name}.json").write_text(text + "\n")
    print(text)


INK = "#102639"
PAPER = "#F6F5F0"
TEAL = "#076A68"
GRAY = "#516270"


class Card:
    """Portrait layouts with type from Matplotlib's bundled fonts."""

    def __init__(self, number, heading, title, subtitle):
        from PIL import Image, ImageDraw

        self.canvas = Image.new("RGB", (1080, 1350), PAPER)
        self.draw = ImageDraw.Draw(self.canvas)
        self.text(52, 43, f"0{number}   /   {heading.upper()}", 25, TEAL, True)
        self.text(52, 90, title, 56, INK, True)
        self.text(52, 165, subtitle, 28, GRAY)

    def text(self, x, y, label, size, color=INK, bold=False):
        import matplotlib
        from PIL import ImageFont

        font_dir = Path(matplotlib.get_data_path()) / "fonts/ttf"
        font = ImageFont.truetype(
            str(font_dir / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size
        )
        if x + font.getlength(label) > 1046:
            raise ValueError("Text too wide: " + label)
        self.draw.text((x, y), label, color, font=font, anchor="lt")

    def panel(self, y, label, pic, height):
        from PIL import Image

        width = round(pic.shape[1] * height / pic.shape[0])
        left = 540 - width // 2
        self.text(left, y, label, 30, INK, True)
        self.canvas.paste(
            Image.fromarray(pic).resize((width, height), Image.Resampling.LANCZOS), (left, y + 42)
        )

    def key(self, x, y, color, label):
        self.draw.rounded_rectangle((x, y, x + 27, y + 27), radius=5, fill=color)
        self.text(x + 39, y + 2, label, 26, INK, True)

    def save(self, name, credit):
        self.draw.line((52, 1265, 1028, 1265), fill="#B8C2C7", width=2)
        self.text(52, 1290, credit, 22, GRAY)
        self.canvas.save(OUT / f"{name}.png")
