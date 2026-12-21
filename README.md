# NASA vision portfolio

Eight Python projects explore real NASA observations, from Manila Bay to Webb’s first deep field. Each volume has its own setup instructions and tests.

## [Volume 2 · Five computer vision projects](vol2/README.md)

[Align two views of Manila](vol2/manila/README.md), [search Webb’s deep field](vol2/webb/README.md), [estimate hurricane winds](vol2/wind/README.md), [track Dimorphos](vol2/dart/README.md) or [rebuild Tycho crater in 3D](vol2/tycho/README.md).

[![Seven carousel slides showing the five Volume 2 projects](outputs/carousel/vol2/overview.jpg)](outputs/carousel/vol2/slides)

[Run Volume 2](vol2/README.md#reproduce-locally) · [Browse the visual assets](outputs/carousel/vol2/contact.jpg) · [See the slide guide and credits](vol2/CAROUSEL.md)

## Volume 1 · Floodwater, Mars terrain and nighttime lights

| [Floodwater near Porto Alegre](flood/README.md) | [Terrain seen by Curiosity](mars/README.md) | [Puerto Rico after Maria](lights/README.md) |
| --- | --- | --- |
| [![April and May HLS images and detected water gain](outputs/carousel/flood.png)](outputs/carousel/flood.png) | [![Curiosity image with expert and predicted classes](outputs/carousel/mars.png)](outputs/carousel/mars.png) | [![Black Marble brightness anomalies](outputs/carousel/lights.png)](outputs/carousel/lights.png) |
| 78.9% water-gain IoU with OPERA | 35.5% mean IoU in a 24-frame pilot | 2,133 of 4,454 eligible pixels flagged for unusually low brightness |

### Run Volume 1 locally

From the repository root, using Python 3.12 on macOS or Linux, set up an isolated environment.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

| Demo | Run one command | What happens |
| --- | --- | --- |
| Flood | `python -m flood.export` | Downloads two HLS scenes and two OPERA map layers, then exports maps and overlap metrics. |
| Mars | `python -m mars.export` | Downloads two checksum-verified Parquet files, trains on CPU and exports comparisons, file list and IoU. |
| Lights | `python -m lights.export` | Reads local HDF5 files or downloads with `EARTHDATA_TOKEN`. See [access instructions](lights/README.md). |

Allow about 160 MiB for the flood inputs, 560 MiB for Mars and 315 MiB for Black Marble. No GPU or notebook required. The first two commands cache public downloads for offline reruns. All commands write to `outputs/` and replace their own previous exports. The tests run offline and use a temporary directory for synthetic figures.

### Read the Volume 1 results

- [Carousel kit](CAROUSEL.md) gives the screenshot order, captions, credits and exact source lines.
- [Flood counts](outputs/flood.json) include both methods’ unique detections. The reference uses the same underlying satellite data.
- [Mars scores](outputs/mars.json) include the confusion matrix and individual frame IoUs. The [manifest](outputs/mars-files.csv) identifies every sampled image and mask.
- [Black Marble results](outputs/lights.json) include counts and San Juan nightly medians. See the [coverage gaps](outputs/lights-coverage.png) before interpreting the map.
- [Black Marble download list](lights/urls.txt) contains the precise HDF5 URLs for a baseline before Irma and a window after Maria.

Each project keeps preparation, modeling, evaluation and export separate. Only derived images, metrics and small manifests belong in Git. Keep data, credentials, environments and checkpoints local. NASA, JPL-Caltech, Copernicus and the cited data providers supplied the underlying observations. The analyses and figures are independent work.
