def compare(gain, clear, first, second):
    overlap = clear & (first <= 2) & (second <= 2)
    reference_gain = (first == 0) & (second > 0)
    both = overlap & gain & reference_gain
    only_index = overlap & gain & ~reference_gain
    only_opera = overlap & ~gain & reference_gain
    n = int(overlap.sum())
    if not n:
        raise ValueError("No shared clear pixels")
    scores = {
        "clear": int(clear.sum()),
        "new": int(gain.sum()),
        "overlap": n,
        "both": int(both.sum()),
        "index_only": int(only_index.sum()),
        "opera_only": int(only_opera.sum()),
        "agreement": float(1 - (only_index | only_opera).sum() / n),
        "gain_iou": float(both.sum() / max(1, (both | only_index | only_opera).sum())),
    }
    return scores, both, only_index, only_opera
