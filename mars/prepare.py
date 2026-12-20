"""Pinned Curiosity subset from a public AI4MARS redistribution."""

import hashlib
from io import BytesIO

import numpy as np
import pyarrow.parquet as pq
from PIL import Image

from common import ROOT, get

DATA = ROOT / "data/mars"
REVISION = "93dbb79de6cd234799750b6129fbfb3b197582fa"
URL = f"https://huggingface.co/datasets/hassanjbara/AI4MARS/resolve/{REVISION}/data"
SHARDS = {
    "train": (
        "train-00000-of-00013.parquet",
        "2baa35ba40b6aff72de170a4a8c13e259d4d22108e496abf120809601a478796",
    ),
    "test_min2": (
        "test_min2-00000-of-00001.parquet",
        "b6f6edcf6f624e37226d12d8747b46556706f20e2a94d959ac73229d722ac7b2",
    ),
}
SIZE = (256, 256)


def shard(split):
    name, sha = SHARDS[split]
    DATA.mkdir(parents=True, exist_ok=True)
    target = DATA / name
    if not target.exists():
        tmp = target.with_suffix(".part")
        with get(f"{URL}/{name}", stream=True) as response, tmp.open("wb") as out:
            for block in response.iter_content(1024 * 1024):
                out.write(block)
        tmp.replace(target)
    with target.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != sha:
            raise ValueError(f"Checksum mismatch. Remove {target} and retry.")
    return pq.ParquetFile(target)


def decode(column, mask=True):
    with Image.open(BytesIO(column["bytes"])) as image:
        method = Image.Resampling.NEAREST if mask else Image.Resampling.BOX
        return np.array(image.convert("L").resize(SIZE, method))


def subset(split, count):
    rows = []
    for batch in shard(split).iter_batches(16):
        for rec in batch.to_pylist():
            if not (rec["has_labels"] and rec["has_masks"]):
                continue
            y = decode(rec["label_mask"])
            outside = (decode(rec["range_mask"]) != 0) | (decode(rec["rover_mask"]) != 0)
            y[outside | (y > 3)] = 255
            if (y < 4).any():
                files = [
                    rec[k]["path"] for k in ("image", "label_mask", "rover_mask", "range_mask")
                ]
                rows.append((files, decode(rec["image"], mask=False), y))
            if len(rows) == count:
                return rows
    raise ValueError("Insufficient labeled samples")
