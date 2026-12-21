import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RAW = ROOT / "data/vol2/originals"
OUT = ROOT / "outputs/carousel/vol2"
REF = json.loads((HERE / "references.json").read_text())
NASA = "https://assets.science.nasa.gov/content/dam/science/"
EO = NASA + "esd/eo/images/imagerecords/"
COOP = "https://data.source.coop/nasa/tropical-storm-competition/"
IMAGES = {
    "tokyo.jpg": EO + "148000/148616/tokyo_oli_2019229_lrg.jpg",
    "sanjose.jpg": EO + "89000/89554/sanjose_oli_2016323_lrg.jpg",
    "iss.jpg": EO + "88000/88643/iss047e099713_lrg.jpg",
    "manila.jpg": EO + "86000/86780/manila_oli_2014038_lrg.jpg",
    "field.png": NASA + "missions/webb/science/2022/07/STScI-01G8H1K2BCNATEZSKVRN9Z69SR.png",
    "dart.mp4": NASA + "cds/svs/a030000/a031100/a031194/dart_impact_replay_1080p25.mp4",
    "tycho.jpg": NASA + "psd/solar/2023/09/5/565736main_M162350671LE_full.jpg",
    "ldem_16.tif": NASA + "cds/svs/a000000/a004700/a004720/ldem_16.tif",
    "features.csv": COOP + "training_set_features.csv",
    "labels.csv": COOP + "training_set_labels.csv",
    "resnet18.pth": "https://download.pytorch.org/models/resnet18-f37072fd.pth",
}


def get(name, url=None):
    dest = RAW / name
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(".part")
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "3",
                "--max-time",
                "300",
                url or IMAGES[name],
                "-o",
                str(tmp),
            ],
            check=True,
        )
        tmp.replace(dest)
    return dest


def fetch(names):
    with ThreadPoolExecutor(6) as pool:
        return list(pool.map(get, names))


if __name__ == "__main__":
    fetch(IMAGES)
