"""Read NASA HLS COGs via Planetary Computer and NASA's event-specific OPERA map."""

from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

import numpy as np
import rasterio
from PIL import Image
from rasterio.windows import Window, bounds

from common import ROOT, get

DATA = ROOT / "data/flood"
SCENES = ["HLS.S30.T22JDM.2024112T133151.v2.0", "HLS.S30.T22JDM.2024127T133149.v2.0"]
BANDS = ["B04", "B03", "B02", "B11", "Fmask"]
PC = "https://planetarycomputer.microsoft.com/api"
OPERA = "https://gis.earthdata.nasa.gov/portal/rest/services/DISASTERS_EX2602_202405_FLOOD_BRAZIL/EX2602_opera_dswx_hls/MapServer"


def download():
    DATA.mkdir(parents=True, exist_ok=True)
    jobs = []
    for scene in SCENES:
        missing = [b for b in BANDS if not (DATA / f"{scene}.{b}.tif").exists()]
        if missing:
            assets = get(f"{PC}/stac/v1/collections/hls2-s30/items/{scene}").json()["assets"]
            token = get(f"{PC}/sas/v1/token/hls2euwest/hls2").json()["token"]
            for b in missing:
                jobs.append((assets[b]["href"] + "?" + token, DATA / f"{scene}.{b}.tif"))

    def fetch(job):
        url, path = job
        content = get(url).content
        with rasterio.MemoryFile(content) as mem, mem.open() as src:
            assert src.width == 3660
        path.write_bytes(content)
        print(path.name, flush=True)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch, jobs))


# 44.1 x 14.4 km across the delta, Canoas and northern Porto Alegre.
WINDOW = Window(1580, 195, 1470, 480)


def hls():
    grid = None
    scenes = []
    for scene in SCENES:
        arrays = []
        for band in BANDS:
            with rasterio.open(DATA / f"{scene}.{band}.tif") as src:
                current = (src.crs.to_epsg(), src.transform, src.shape)
                if grid is None:
                    grid = current
                if current != grid or grid[0] != 32622 or src.res != (30, 30):
                    raise ValueError("Expected identical HLS grids in UTM 22N")
                arrays.append(
                    src.read(1, window=WINDOW, masked=True).astype("float32").filled(np.nan)
                )
        scenes.append(np.stack(arrays))
    return scenes, bounds(WINDOW, grid[1])


def reference(layer, bbox):
    path = DATA / f"opera-{layer}-{'_'.join(map(str, bbox))}.png"
    if not path.exists():
        params = {
            "bbox": ",".join(map(str, bbox)),
            "bboxSR": 32622,
            "imageSR": 32622,
            "size": f"{WINDOW.width},{WINDOW.height}",
            "format": "png32",
            "transparent": "true",
            "layers": f"show:{layer}",
            "f": "image",
        }
        content = get(OPERA + "/export", params=params).content
        image = Image.open(BytesIO(content)).convert("RGBA")
        image.save(path)
    rgba = np.asarray(Image.open(path))
    # Event map legend. Transparent means class 0 OR no coverage.
    # Use only inside the event mosaic, with valid HLS on both dates.
    colors = [(0, 0, 0, 0), (0, 0, 255, 255), (180, 213, 244, 255)]
    labels = np.full(rgba.shape[:2], 255, dtype=np.uint8)
    for value, color in enumerate(colors):
        labels[(rgba == color).all(axis=-1)] = value
    if not (labels == 0).any() or not (labels == 1).any():
        raise ValueError("Unexpected OPERA renderer")
    return labels
