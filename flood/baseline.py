"""Clear-pixel MNDWI change detection."""

import numpy as np


def water(scene):
    _red, green, _blue, swir, qa = scene
    # Fmask bits 0–4: cirrus, cloud, adjacent, shadow, snow.
    flags = np.nan_to_num(qa, nan=255).astype(np.uint8)
    clear = (flags & 0b11111) == 0
    valid = np.isfinite(scene).all(axis=0) & (scene[:4] >= 0).all(axis=0)
    valid &= clear & ((green + swir) > 0)
    index = np.full_like(green, np.nan, dtype=float)
    np.divide(green - swir, green + swir, out=index, where=valid)
    return index > 0, valid


def change(before, after):
    old, a = water(before)
    new, b = water(after)
    return new & ~old & a & b, a & b
