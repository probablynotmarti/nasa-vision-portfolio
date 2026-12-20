# Carousel kit

Open the full-size PNGs. All eight are **real runs**, 1080 × 1350, with credits in the footer. No reference illustration is included. Start with the flood triptych so the satellite images establish what changed before showing the code.

| Asset | What it shows | One sentence for the slide |
| --- | --- | --- |
| [1 · Flood](outputs/carousel/flood.png) | April 21 → May 6 → newly detected water | I used two NASA satellite images to map where water appeared near Porto Alegre during the May 2024 floods. |
| [2 · Eastern delta](outputs/flood-detail.png) | Cyan gain over the May image, with excluded pixels in gray | I removed water that was already there and skipped pixels I couldn’t compare on both dates. |
| [3 · Disagreement](outputs/flood-disagreement.png) | The same crop compared with OPERA | My map and NASA’s OPERA product had 78.9% overlap by IoU for newly detected water across the comparison area. |
| [4 · Curiosity](outputs/carousel/mars.png) | Rover image and two masks, including a recognizable bedrock patch | I trained a small model on 100 rover images and got 35.5% mean IoU across four terrain classes on 24 separate expert-labeled frames. |
| [5 · Failure](outputs/mars-failure.png) | Expert soil in orange versus mostly predicted sand in yellow | On this frame my model confused soil with sand and matched just 9.3% of labeled pixels. |
| [6 · Puerto Rico](outputs/carousel/lights.png) | Shared coverage before and after Maria, with flagged pixels in red | I used NASA nighttime imagery to find unusual drops in brightness after Hurricane Maria, including a cluster around San Juan. |
| [7 · San Juan](outputs/lights-series.png) | Median of nightly radiance medians from a fixed area | My San Juan sample went from 44.7 to 6.2 nW cm⁻² sr⁻¹, but only two nights after the storm had enough usable data. |
| [8 · Coverage](outputs/lights-coverage.png) | Each period’s usable coverage shown separately | I left much of western Puerto Rico gray because the satellite didn’t get enough clear readings there. |

The flood score covers the full shared area, including the assumption about transparent land in the [method notes](flood/README.md). OPERA draws on the same HLS input. The two Mars percentages printed on the images describe individual frames. The model scored zero IoU for large rocks in this pilot. See the [per-class results](mars/README.md).

## Code screenshots

| Exact range | Status and content | One sentence for the slide |
| --- | --- | --- |
| [flood/baseline.py lines 6–15](flood/baseline.py#L6-L15) | Ran on HLS · 10 lines | I compared green and shortwave infrared reflectance after filtering out clouds, shadows and invalid pixels. |
| [mars/train.py lines 19–28](mars/train.py#L19-L28) | Ran on AI4MARS · 10 lines | I trained 48 decision trees on up to 1,200 labeled pixels per training image. |
| [lights/baseline.py lines 8–21](lights/baseline.py#L8-L21) | Ran on VNP46A2 v2 · 14 lines | I compared each pixel with its usual brightness and skipped locations without enough clear nights. |

The Puerto Rico map shows brightness anomalies. A flagged pixel cannot establish that a particular building lost power. Only 4,454 of 10,061 sufficiently bright baseline pixels had enough post-storm observations. The percentage flagged cannot be extrapolated to all customers or the whole island.

Credits for reposting are NASA HLS and modified Copernicus Sentinel-2 data (2024), NASA JPL ARIA and OPERA for the comparison, NASA/JPL-Caltech and AI4MARS contributors for rover images and annotations, and NASA Black Marble VNP46A2 v2 for nighttime lights. The model predictions, overlays and figures were produced by these scripts.
