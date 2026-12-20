"""A pixel classifier with multiscale texture features, running on CPU."""

import numpy as np
from scipy.ndimage import sobel, uniform_filter
from sklearn.ensemble import ExtraTreesClassifier


def features(image):
    x = image.astype(np.float32) / 255
    gradient = np.hypot(sobel(x, axis=0), sobel(x, axis=1))
    channels = [x, gradient, np.indices(x.shape)[0] / x.shape[0]]
    for size in (5, 15, 41):
        mean = uniform_filter(x, size)
        variance = uniform_filter(x * x, size) - mean**2
        channels.extend([mean, np.sqrt(variance.clip(0)), uniform_filter(gradient, size)])
    return np.stack(channels, axis=-1).astype("float32").reshape(x.size, -1)


def train(rows):
    rng = np.random.default_rng(42)
    samples, labels = [], []
    for _, image, mask in rows:
        valid = np.flatnonzero(mask.ravel() < 4)
        idx = rng.choice(valid, min(1200, len(valid)), replace=False)
        samples.append(features(image)[idx])
        labels.append(mask.ravel()[idx])
    model = ExtraTreesClassifier(n_estimators=48, min_samples_leaf=8, random_state=42, n_jobs=2)
    return model.fit(np.vstack(samples), np.concatenate(labels))


def predict(model, image):
    probs = model.predict_proba(features(image)).reshape(*image.shape, -1)
    smoothed = uniform_filter(probs, size=(7, 7, 1))
    return model.classes_[smoothed.argmax(axis=-1)]
