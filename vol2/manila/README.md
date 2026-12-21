# 01 · GeoGuessr from Space

**Real run, assisted alignment.** The automatic search rejected every candidate. The useful result is an alignment of two known Manila views. [Connecting lines](../../outputs/carousel/vol2/01-manila/hero.png) · [Registered blend](../../outputs/carousel/vol2/01-manila/alignment.png) · [Landmark errors](../../outputs/carousel/vol2/01-manila/landmarks.png)

After [setup](../README.md) run `python -m vol2.manila.run`. The script downloads all four large images. It rotates the astronaut view clockwise and extracts contrast-equalized SIFT keypoints at widths of 650 and 1,000 pixels. The reference views use 2,200 pixels. Root-normalized descriptors are matched by FLANN with a 0.8 nearest-to-next-nearest ratio. RANSAC uses 10 native gallery pixels and seed 42. Ranking score is inlier count times occupied cells on a 4 × 4 query grid. We require 12 inliers, five occupied cells, convex orientation-preserving corners, plausible area and edge ratios.

No transform qualified. Clouds, oblique perspective, different fields of view and the false-color composite make the matching difficult. There is no city-rank claim. This is a closed three-image search inspired by [EarthMatch, CVPRW 2024](https://earthloc-and-earthmatch.github.io/) and [its implementation](https://github.com/gmberton/EarthMatch).

## What the lines mean

The lines connect manually identified landmarks. The fit retained 10 of 11 control pairs with a 16-pixel RANSAC tolerance on the resized grid. The ISS grid is 820 × 1,232. The 2014 EO crop begins at (2800, 1780), measures 1220 × 1480 and is plotted at 80%. The blend uses the resulting projective transform. Four other landmarks were marked separately and never passed to the fit. Their errors were 9.83, 16.14, 18.05 and 14.94 native Landsat image pixels, median 15.54. The marks are approximate and not surveyed geographic coordinates. See [metrics](../../outputs/carousel/vol2/01-manila/metrics.json) and the CONTROL and CHECK arrays in [run.py](run.py).

## Source images

- [ISS047-E-99713](https://science.nasa.gov/earth/earth-observatory/manila-philippines-88643/) · May 6, 2016. Expedition 47, ISS Crew Earth Observations Facility. Image courtesy of the [Earth Science and Remote Sensing Unit, NASA Johnson Space Center](https://eol.jsc.nasa.gov/). [Credit guidance](https://eol.jsc.nasa.gov/faq/).
- [Landsat 8 OLI Manila](https://science.nasa.gov/earth/earth-observatory/the-growth-of-manila-86780/) · February 7, 2014. NASA Earth Observatory, Jesse Allen using USGS Landsat data. The 1988 scene is excluded.
- [Tokyo Bay](https://science.nasa.gov/earth/earth-observatory/heating-up-in-tokyo-148616/) · August 17, 2019, Joshua Stevens. [San Jose and southern San Francisco Bay](https://science.nasa.gov/earth/earth-observatory/a-clearer-view-of-silicon-valley-89554/) · November 18, 2016, Jesse Allen. Both NASA Earth Observatory, Landsat data from USGS.
