"""Extract a latitude strip from the uncompressed, row-major NASA TIFF."""

import hashlib
import subprocess

import numpy as np

from ..files import IMAGES, RAW

URL = IMAGES["ldem_16.tif"].replace("16.tif", "64.tif")
START = 8360
END = 8710
WIDTH = 23040
FIRST = 8 + START * WIDTH * 4
LAST = 8 + END * WIDTH * 4 - 1


def read():
    path = RAW / "ldem_64_rows8360-8709.f32"
    path.parent.mkdir(exist_ok=True, parents=True)
    if not path.exists():
        tmp = path.with_suffix(".part")
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "3",
                "--max-filesize",
                str(LAST - FIRST + 1),
                "-r",
                f"{FIRST}-{LAST}",
                URL,
                "-o",
                str(tmp),
            ],
            check=True,
        )
        tmp.replace(path)
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "9537c9db3e06e09534b4d0e02087ce370b88ae6df9b213c3e8a6a2438942a51e"
    ):
        raise ValueError("Unexpected lunar strip. Verify the source TIFF layout before reuse.")
    z = np.fromfile(path, dtype="<f4").reshape(END - START, WIDTH)
    return z[:, 10560:11032]


if __name__ == "__main__":
    print(read().shape)
