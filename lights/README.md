# Which parts of Puerto Rico went unusually dark?

**Implemented, awaiting data.** Earthdata returned HTTP 401 on an unauthenticated request. The offline test exercises the HDF5 reader, quality filtering, detection and rendering with temporary synthetic data. There is no real result yet.

## Download the case study

1. Sign in to [NASA Earthdata](https://urs.earthdata.nasa.gov/) and authorize LAADS access if prompted.
2. Save the 18 [direct downloads](urls.txt) in `data/lights/` at the repository root with their [original filenames](files.txt). Alternatively export a valid Earthdata user token as `EARTHDATA_TOKEN` locally for the command to fetch missing files. Never commit the token.
3. Run `python -m lights.export` from the root.

The filenames come from [NASA CMR](https://cmr.earthdata.nasa.gov/search/granules.json?short_name=VNP46A2&point=-66.1,18.4&temporal=2017-08-21T00:00:00Z,2017-09-28T23:59:59Z&page_size=100). Select **VNP46A2 collection 002**, tile **h11v07**, days 233–245 and 267–271 of 2017. These are 13 baseline nights (Aug 21–Sep 2, before Irma) and five nights after Maria (Sep 24–28). No intervening nights are sampled. Crop bounds are 67.375° W to 65.125° W and 17.875° N to 18.625° N. The crop includes the main island and nearby coastal areas.

## Method and interpretation

Use the observed DNB_BRDF-Corrected_NTL layer in [Black Marble VNP46A2 v2](https://doi.org/10.5067/VIIRS/VNP46A2.002), skipping gap-filled values. Follow the [NASA collection 2 guide](https://landweb.modaps.eosdis.nasa.gov/data/userguide/BlackMarbleUserGuide_Collection2.0_20241203.pdf), tables 6 and 8–10. Radiance is already a float in nW cm⁻² sr⁻¹. Retain high-quality, confidently clear nighttime land or coastal pixels with medium or high cloud-mask quality. Reject shadow, cirrus, snow, aurora, eclipse, negative or missing values. A valid zero stays zero.

Require four clear nights before and two after. Compare medians where baseline brightness reaches 5. Flag a decline larger than both half the baseline and three times the robust spread (1.4826 × median absolute deviation). These are fixed exploratory thresholds. The map uses a shared log stretch capped at 60, with gray for inadequate coverage including masked water. Coastal mixtures, weather, viewing geometry, previous storm impacts and changes in activity can affect brightness.

A successful run writes the three-panel `outputs/carousel/lights.png`, `outputs/lights-coverage.png` and `outputs/lights.json`. A San Juan area scatter plot, `outputs/lights-series.png`, requires at least two sampled dates per period with ≥50% valid pixels in the 24 × 24 box centered near 18.425° N, 66.075° W. The contributing pixels can differ by night.

The [September 28 US Department of Energy situation report](https://www.energy.gov/documents/hurricanes-maria-irma-and-harvey-event-summary-september-28-2017pdf) documents widespread loss of power during the post-storm window. Only a qualitative check of the overall pattern is warranted. Island-wide customer estimates cannot verify individual locations or the flagged pixel fraction. No comparison has been made without imagery. Label detections **brightness anomalies**. See [NASA interpretation guidance](https://science.data.nasa.gov/disasters/data-gallery/black-marble-brdf) and [NASA's Maria visuals](https://svs.gsfc.nasa.gov/30908/) for context. Neither supplies demo results.
