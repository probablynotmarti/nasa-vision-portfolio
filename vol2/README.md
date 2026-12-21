# Computer vision with NASA data · Volume 2

Can a photo help you line up a city, search a star field or estimate the wind inside a storm? These five laptop experiments start with actual observations. Only the storm project fits a predictive model. The galaxy search and wind regressor use a frozen ImageNet encoder.

[![Seven previews and the complete layer index](../outputs/carousel/vol2/contact.jpg)](../outputs/carousel/vol2/contact.jpg)

[Slide copy and screenshot guide](CAROUSEL.md) · [Source preview](../outputs/carousel/vol2/sources.jpg) · [Asset ledger](../outputs/carousel/vol2/assets.csv) · [Seven slides](../outputs/carousel/vol2/slides)

## Reproduce locally

Use Python 3.12 and curl from the repository root, the directory containing both `vol2/` and `outputs/`. These commands were tested on Apple Silicon. Keep this environment separate from the original demos.

```sh
python3.12 -m venv vol2/.venv
source vol2/.venv/bin/activate
python -m pip install -r vol2/requirements.txt
python -m unittest vol2.test_projects.Offline -v
python -m vol2.all
python -m unittest vol2.test_projects -v
```

The first run fetches the public source files and ResNet-18 weights with no account or API key. The storm subset takes 768 small image requests. Allow about 400 MB for data and outputs plus Python packages. Each command below also works independently. Run the final two export commands after all five if you want to rebuild the layout and index separately.

| Case study | Direct command | Measured result | Preview |
| --- | --- | --- | --- |
| [Manila](manila/README.md) | `python -m vol2.manila.run` | Assisted alignment, 15.54 px median error on 4 landmarks | [Pair](../outputs/carousel/vol2/01-manila/hero.png) |
| [Webb](webb/README.md) | `python -m vol2.webb.run` | 11 of 12 rotated crops retrieved at rank one | [Matches](../outputs/carousel/vol2/02-webb/neighbors.png) |
| [Hurricane wind](wind/README.md) | `python -m vol2.wind.run` | 14.67 kn RMSE across 160 frames from 10 unseen storms | [Curve](../outputs/carousel/vol2/03-wind/curve.png) |
| [DART](dart/README.md) | `python -m vol2.dart.run` | 0.901 mean IoU on 3 hand-traced frames | [Sequence](../outputs/carousel/vol2/04-dart/hero.png) |
| [Tycho](tycho/README.md) | `python -m vol2.tycho.run` | 2.19 km above the selected floor | [Relief](../outputs/carousel/vol2/05-tycho/hero.png) |

All five ran on real data. The automatic Manila search abstained. The two validation tests under `Products` check exported results and seven tests under `Offline` check methods without network access. Passing the tests does not independently validate the science.

- `python -m vol2.preview` fetches the first six reference views and writes a source-only contact sheet.
- `python -m vol2.layout` typesets transparent code and equations, then composes the seven 1080 × 1350 slides. Use Helvetica Neue when installed. The fallback DejaVu Sans may wrap differently.
- `python -m vol2.inventory` assembles method diagrams, contact sheets and the provenance CSV. Run after layout. The separate 16-pixel/degree lunar preview TIFF in the original inventory is optional and available via `python -m vol2.files`. The measured case uses the 64-pixel/degree strip.

The raw cache lives under `data/vol2/originals/` and stays out of Git. The asset ledger gives checksums, URLs, transformations and credits. For an offline run with a source bundle, extract that bundle into the repository root. Obtain the publicly available weights once via `python -c "from vol2.files import get; get('resnet18.pth')"` before disconnecting. No checkpoint is distributed. The demos write to `outputs/carousel/vol2/` only. No older demo has to run first.

## Reuse

Read [NASA’s media guidance](https://www.nasa.gov/nasa-brand-center/images-and-media/) and the individual credits below each case before republishing. Credit source imagery and distinguish it from our overlays, plots and measurements. The names GeoGuessr and Google Lens describe the ideas. Neither service is used. There is no endorsement by NASA or the other providers. No reference creator imagery, logos or personal photos are included. Educational-use guidance does not settle permission for sponsored campaigns.
