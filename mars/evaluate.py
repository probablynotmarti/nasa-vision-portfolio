import numpy as np

CLASSES = ["Soil", "Bedrock", "Sand", "Large rock"]


def confusion(truth, prediction):
    valid = truth < 4
    pair = truth[valid] * 4 + prediction[valid]
    return np.bincount(pair, minlength=16).reshape(4, 4)


def scores(matrix):
    hit = np.diag(matrix)
    union = matrix.sum(axis=0) + matrix.sum(axis=1) - hit
    iou = np.divide(hit, union, out=np.full(4, np.nan), where=union > 0)
    return {
        "mean_iou": float(np.nanmean(iou)),
        "iou": {k: float(v) if np.isfinite(v) else None for k, v in zip(CLASSES, iou)},
        "confusion": matrix.tolist(),
    }
