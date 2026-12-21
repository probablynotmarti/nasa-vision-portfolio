"""Single-frame sustained wind regression with unseen-storm evaluation."""

import numpy as np
from PIL import Image
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupShuffleSplit

from ..art import BG, GOLD, ICE, chart, fit, folder, report, txt
from .data import download, sample


def split(groups):
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train, test = next(splitter.split(groups, groups=groups))
    assert set(groups[train]).isdisjoint(groups[test])
    return train, test


def regression(features, y, train, test):
    model = Ridge(alpha=100.0)
    model.fit(features[train], y[train])
    prediction = model.predict(features[test])
    baseline = y[train].mean()
    rmse = lambda pred: float(np.sqrt(np.mean((pred - y[test]) ** 2)))
    return prediction, rmse(prediction), rmse(baseline)


def main():
    import csv

    from matplotlib import colormaps

    from ..encoder import embed

    out = folder("03-wind")
    rows = sample()
    groups = np.array([r["Storm ID"] for r in rows])
    y = np.array([r["Wind Speed"] for r in rows])
    train, test = split(groups)
    originals = [Image.open(p).convert("L") for p in download()]
    features = embed([np.asarray(fit(im.convert("RGB"), 224, 224)) for im in originals])
    pred, score, null = regression(features, y, train, test)
    for i in train:
        rows[i].update(split="train", prediction="")
    for i, value in zip(test, pred):
        rows[i].update(split="test", prediction=float(value))
    with (out / "split.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    # Illustrate the test storm with the largest range of recorded intensities.
    key = max(np.unique(groups[test]), key=lambda k: np.ptp(y[groups == k]))
    idx = test[groups[test] == key]
    hrs = np.array([int(rows[i]["Relative Time"]) / 3600 for i in idx])
    forecast = pred[groups[test] == key]
    examples = [3, int(y[idx].argmax()), 14]
    report(
        out,
        dict(
            train=len(train),
            test=len(test),
            train_storms=np.unique(groups[train]).tolist(),
            test_storms=np.unique(groups[test]).tolist(),
            rmse_knots=score,
            mean_rmse_knots=null,
            featured=str(key),
            ids=[rows[idx[j]]["Image ID"] for j in examples],
        ),
    )
    hero = Image.new("RGB", (2490, 890), BG)
    for col, j in enumerate(examples):
        frame = originals[idx[j]]
        rgb = Image.fromarray(
            colormaps["inferno"](np.asarray(frame) / 255, bytes=True)[:, :, :3]
        )
        rgb.save(out / f"frame_{col + 1}.png")
        hero.paste(fit(rgb, 810, 810), (col * 830 + 10, 0))
        txt(
            hero,
            (col * 830 + 415, 849),
            f"{chr(65 + col)}    +{hrs[j]:.1f} h",
            43,
            GOLD,
            anchor="mm",
        )
    hero.save(out / "hero.png")
    fig, ax = chart(11, 4.7)
    for series, name, color in [(y[idx], "Recorded", GOLD), (forecast, "Estimated", ICE)]:
        ax.plot(hrs, series, lw=2.8, label=name, color=color)
    for j, label in zip(examples, "ABC"):
        ax.scatter(hrs[j], y[idx[j]], s=105, color=GOLD, zorder=4)
        ax.annotate(
            label,
            (hrs[j], y[idx[j]]),
            xytext=(0, 12),
            textcoords="offset points",
            ha="center",
            color=GOLD,
            weight="bold",
            size=15,
        )
    ax.set_ylim(0, max(y[idx].max(), forecast.max()) * 1.22)
    ax.set_xlabel(f"Hours from start of storm {key}", color="white", fontsize=15)
    ax.set_ylabel("Wind (knots)", color="white", fontsize=15)
    ax.legend(frameon=False, labelcolor="white", fontsize=14, ncol=2, loc="upper left")
    fig.savefig(out / "curve.png")
    fig, ax = chart(7, 6)
    ax.scatter(y[test], pred, c=ICE, alpha=0.72, s=30)
    ax.plot([0, 150], [0, 150], "--", color=GOLD)
    ax.set_xlabel("Recorded (knots)", color="white", fontsize=14)
    ax.set_ylabel("Estimated (knots)", color="white", fontsize=14)
    fig.savefig(out / "all-storms.png")


if __name__ == "__main__":
    main()
