# 02 · Google Lens for Galaxies

**Real run.** [Search field](../../outputs/carousel/vol2/02-webb/hero.png) · [Visual neighbors](../../outputs/carousel/vol2/02-webb/neighbors.png) · [Brightness comparison](../../outputs/carousel/vol2/02-webb/brightness.png) · [Rotation failure](../../outputs/carousel/vol2/02-webb/rotation.png)

After [setup](../README.md) run `python -m vol2.webb.run`. The input is the 4537 × 4630 display PNG [Webb’s First Deep Field, SMACS 0723](https://science.nasa.gov/asset/webb/webbs-first-deep-field-nircam-image/), July 2022, STScI-01G8H1K2BCNATEZSKVRN9Z69SR. Credit NASA, ESA, CSA, STScI. [STScI use policy](https://www.stsci.edu/copyright).

Subtract a broad Gaussian background from a lightly smoothed grayscale image, threshold above 18 display levels and locate connected islands. Watershed separates local maxima. A first pass using a 27-pixel maxima window split the query arc into pieces. We inspected the artwork and changed this to 101 pixels, retaining a seed for isolated faint components. This is exploratory. Size and area filters, square context padding and edge checks produced **508 crops** from 3,554 initial components.

Query 113 is the box (2543, 1044, 2911, 1412), selected near the curved arc. See [pixel coordinates](../../outputs/carousel/vol2/02-webb/catalog.csv), origin top left, with upper limits exclusive. Resize each RGB crop to 224 square, normalize by ImageNet channels and use the 512-dimensional average-pool output of [ResNet-18](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.resnet18.html). Rank by cosine of unit vectors. Greedily exclude the query and any intersecting boxes. The comparison sorts by absolute difference in mean RGB brightness with the same exclusion.

The visual results were 252, 65, 288 and 374. Crop 65 looks like a smooth bright oval. The brightness baseline instead starts with 313, a colorful diffraction pattern. Neither method can establish physical identity. The image contains stars, diffraction spikes and overlapping galaxies, and the query also includes a bright neighbor.

## Robustness

Rotate 12 evenly spaced catalog crops by 90° counterclockwise. Search the original unrotated catalog with the originals deliberately retained for this test. Eleven returned their source first, all twelve in the first five. Crop 507 placed third. [Ranks and scores](../../outputs/carousel/vol2/02-webb/metrics.json) measure crop recovery under rotation, not scientific classification or photometry. No model was fine-tuned.
