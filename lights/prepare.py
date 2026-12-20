"""NASA Black Marble VNP46A2 collection 002, tile h11v07."""

import os
from datetime import datetime
from pathlib import Path

import h5py
import numpy as np

from common import ROOT

DATA = ROOT / "data/lights"
FILES = Path(__file__).with_name("files.txt").read_text().splitlines()
DATES = [datetime.strptime(name.split(".")[1], "A%Y%j").date() for name in FILES]
FIELD = "HDFEOS/GRIDS/VIIRS_Grid_DNB_2d/Data Fields"
# Upper-left (-70,20); 240 samples per degree. North at top.
CROP = np.s_[330:510, 630:1170]


def download():
    import requests

    DATA.mkdir(parents=True, exist_ok=True)
    urls = Path(__file__).with_name("urls.txt").read_text().splitlines()
    for name, url in zip(FILES, urls, strict=True):
        if url != f"https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/VNP46A2/{name}":
            raise ValueError("Unexpected URL in manifest")
        path = DATA / name
        if path.exists():
            continue
        token = os.getenv("EARTHDATA_TOKEN")
        if not token:
            raise SystemExit(
                f"Missing {name}. Download lights/urls.txt entries to data/lights/ "
                "or set EARTHDATA_TOKEN locally and rerun."
            )
        response = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=120)
        if not response.ok or not response.content.startswith(b"\x89HDF"):
            raise SystemExit(
                f"Earthdata download failed for {name} (HTTP {response.status_code}). "
                "See lights/README.md for manual download."
            )
        path.write_bytes(response.content)


def quality(light, mandatory, cloud, snow):
    land = np.isin((cloud >> 1) & 7, [0, 1, 5])
    night = (cloud & 1) == 0
    reliable = ((cloud >> 4) & 3) >= 2
    clear = ((cloud >> 6) & 3) == 0
    clean = (cloud & 0b11011100000000) == 0  # bits 8–10, 12–13
    valid = night & land & reliable & clear & clean & (snow == 0) & (mandatory == 0)
    return np.where(valid & np.isfinite(light) & (light >= 0), light, np.nan)


def read(path):
    with h5py.File(path) as file:
        fields = file[FIELD]
        # Collection 2 uses float radiance at scale 1. Never use the gap-filled SDS.
        names = ["DNB_BRDF-Corrected_NTL", "Mandatory_Quality_Flag", "QF_Cloud_Mask", "Snow_Flag"]
        if any(fields[k].shape != (2400, 2400) for k in names):
            raise ValueError(f"Wrong grid in {path.name}")
        return quality(*(fields[k][CROP] for k in names))


def land_footprint(paths):
    """Use the majority land/coast classification only for map context."""
    masks = []
    for path in paths:
        with h5py.File(path) as file:
            flags = file[FIELD]["QF_Cloud_Mask"][CROP]
            masks.append(np.isin((flags >> 1) & 7, [0, 1, 5]))
    return np.mean(masks, axis=0) >= 0.5
