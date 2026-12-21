"""Tycho local tangent-plane mesh, orthographic projection and summit transect."""

import cv2
import numpy as np
from PIL import Image, ImageDraw

from ..art import GOLD, chart, folder, report, txt
from ..files import get
from .data import END, START, read


def grid():
    km_per_degree = np.pi * 1737.4 / 180
    lat = 90 - (np.arange(START, END) + 0.5) / 64
    lon = (np.arange(10560, 11032) + 0.5) / 64 - 180
    east = (lon + 11.32) * km_per_degree * np.cos(np.deg2rad(43.37))
    north = (lat + 43.37) * km_per_degree
    x, y = np.meshgrid(east, north)
    return x, y, read()


def mesh(path, x, y, z):
    """Binary PLY with native horizontal and vertical units, no exaggeration."""
    v = np.stack((x, y, z), axis=-1).reshape(-1, 3).astype("<f4")
    i = np.arange(z.size).reshape(z.shape)[:-1, :-1].ravel()
    w = z.shape[1]
    faces = np.concatenate(
        [np.stack((i, i + w, i + 1), 1), np.stack((i + 1, i + w, i + w + 1), 1)]
    )
    f = np.empty(len(faces), dtype=[("count", "u1"), ("points", "<i4", 3)])
    f["count"] = 3
    f["points"] = faces
    with path.open("wb") as stream:
        stream.write(
            f"ply\nformat binary_little_endian 1.0\ncomment x east y north z elevation in km\nelement vertex {len(v)}\nproperty float x\nproperty float y\nproperty float z\nelement face {len(f)}\nproperty list uchar int vertex_indices\nend_header\n".encode()
        )
        v.tofile(stream)
        f.tofile(stream)


def render(x, y, z):
    # Rotate into camera space. Uniform sampling over the height mesh.
    angle = np.deg2rad(19)
    s, c = np.sin(angle), np.cos(angle)
    size = 3000
    u, v = np.meshgrid(
        np.linspace(-105, 105, size, dtype="f"), np.linspace(105, -105, size, dtype="f")
    )
    xs = (u * c - v * s - x[0, 0]) / (x[0, 1] - x[0, 0])
    ys = (u * s + v * c - y[0, 0]) / (y[1, 0] - y[0, 0])
    valid = (xs > 0) & (ys > 0) & (xs < z.shape[1] - 1) & (ys < z.shape[0] - 1)
    zz = cv2.remap(
        z, xs.astype("f"), ys.astype("f"), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
    )
    dy, dx = np.gradient(zz * 2.6, 210 / size)
    # Raking light from camera left. Test horizon along each scan line.
    light = (0.23 + dx + 0.12 * dy) / np.sqrt(1.067 + dx * dx + dy * dy)
    horizon = np.where(valid, zz * 2.6 + u * 0.23, -1000)
    shadow = horizon < np.maximum.accumulate(horizon, axis=1) - 0.003
    lum = 0.12 + np.maximum(light, 0) * np.where(shadow, 0.1, 1.0) + 0.085 * (zz + 3) / 5
    color = (
        (np.stack([lum * 275, lum * 241 + 7, lum * 203 + 17], axis=2))
        .clip(0, 255)
        .astype("uint8")
    )
    # Parallel projection of cross-sections. Far rows draw first for hidden surface removal.
    elev = np.deg2rad(29)
    row = np.rint(850 - (v * np.sin(elev) + zz * 2.6 * np.cos(elev)) * size / 210).astype(
        "int32"
    )
    frame = np.zeros((1750, size, 4), dtype="uint8")
    prev = row[0]
    for j, r in enumerate(row):
        columns = np.flatnonzero(valid[j])
        for k in range(1 + max(0, int((r - prev).max()))):
            a = columns if k == 0 else columns[(r - prev)[columns] > k]
            frame[r[a] - k, a, :3] = color[j, a]
            frame[r[a] - k, a, 3] = 255
        prev = r
    pic = Image.fromarray(frame)
    return pic.crop(pic.getbbox())


def main():
    out = folder("05-tycho")
    get("tycho.jpg")
    x, y, z = grid()
    radius = np.hypot(x, y)
    i, j = np.unravel_index(np.argmax(np.where(radius < 8, z, -np.inf)), z.shape)
    floor = np.median(z[(radius >= 12) & (radius <= 25)])
    relief = float(z[i, j] - floor)
    # Rim crests in the 32–49 km bands on either side of this section.
    rims = [
        int(np.argmax(np.where((side * x[i] >= 32) & (side * x[i] <= 49), z[i], -np.inf)))
        for side in (-1, 1)
    ]
    width = float(np.diff(x[i, rims])[0])
    report(
        out,
        dict(
            peak_km=float(z[i, j]),
            floor_km=float(floor),
            relief_km=relief,
            width_km=width,
            peak_row=int(i),
            peak_col=int(j),
            step_km=[x[0, 1] - x[0, 0], y[0, 0] - y[1, 0]],
        ),
    )
    mesh(out / "tycho.ply", x, y, z)
    render(x, y, z).save(out / "hero.png")
    from matplotlib import colormaps

    top = Image.fromarray(
        colormaps["cividis"](((z + 3.6) / 5.6).clip(0, 1), bytes=True)[:, :, :3]
    ).resize((1500, 1522))
    d = ImageDraw.Draw(top)
    py = int((i + 0.5) * 1522 / len(z))
    d.line([0, py, 1500, py], fill=GOLD, width=10)
    d.ellipse(
        (1500 * j / z.shape[1] - 21, py - 21, 1500 * j / z.shape[1] + 21, py + 21), fill="white"
    )
    txt(top, (65, 72), "N ↑", 66)
    top.save(out / "locator.png")
    fig, ax = chart(11, 4.6)
    ax.plot(x[i], z[i] - floor, color=GOLD, lw=2.5)
    ax.fill_between(x[i], z[i] - floor, -0.6, color=GOLD, alpha=0.09)
    ax.scatter(x[i, rims], z[i, rims] - floor, color="white", zorder=5)
    ax.scatter(x[i, j], relief, color=GOLD)
    ax.text(x[i, j], relief + 0.4, f"{relief:.2f} km", ha="center", color=GOLD, fontsize=16)
    ax.axhline(0, ls="--", color="white", alpha=0.5)
    ax.set_xlim(x.min(), x.max())
    ax.set_ylabel("Above floor (km)", color="white", fontsize=15)
    ax.set_xlabel("West to east (km)", color="white", fontsize=15)
    fig.savefig(out / "profile.png")
    np.savetxt(
        out / "section.csv",
        np.column_stack((x[i], z[i])),
        delimiter=",",
        header="east_km,elevation_km",
        comments="",
    )


if __name__ == "__main__":
    main()
