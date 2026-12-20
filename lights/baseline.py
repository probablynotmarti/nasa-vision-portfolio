"""Robust brightness change, in nW cm^-2 sr^-1."""

import warnings

import numpy as np


def anomalies(before, after):
    pre_n = np.isfinite(before).sum(axis=0)
    post_n = np.isfinite(after).sum(axis=0)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", "All-NaN slice encountered")
        baseline = np.nanmedian(before, axis=0)
        recent = np.nanmedian(after, axis=0)
        mad = np.nanmedian(np.abs(before - baseline), axis=0)
    covered = (pre_n >= 4) & (post_n >= 2)
    eligible = covered & (baseline >= 5)
    drop = baseline - recent
    threshold = np.maximum(0.5 * baseline, 3 * 1.4826 * mad)
    flagged = eligible & (drop > threshold)
    return baseline, recent, covered, eligible, flagged
