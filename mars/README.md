# Can a small model tell Martian terrain apart?

Run `python -m mars.export` from the root. This CPU pilot distinguishes some bedrock and soil, struggles with sand and misses every labeled large-rock pixel in the sample.

## Data and split

[NASA AI4MARS](https://data.nasa.gov/dataset/ai4mars-a-dataset-for-terrain-aware-autonomous-driving-on-mars) · [Research record](https://ntrs.nasa.gov/citations/20220008371) · [NASA archive](https://zenodo.org/records/15995036) · [Pinned Curiosity redistribution](https://huggingface.co/datasets/hassanjbara/AI4MARS/tree/93dbb79de6cd234799750b6129fbfb3b197582fa/data)

The command uses the public MSL Parquet redistribution (via Kaggle), versioned by commit `93dbb79de6cd234799750b6129fbfb3b197582fa`. Its exact equivalence to the Zenodo release has not been independently checked. To download manually, place the two files below in `data/mars/`. SHA-256 digests are in [prepare.py](prepare.py).

| File | Use |
| --- | --- |
| `train-00000-of-00013.parquet` | First 100 eligible crowd-labeled frames in shard 0 |
| `test_min2-00000-of-00001.parquet` | First 24 eligible expert-labeled frames for evaluation only |

Eligibility requires labels, rover and range masks and at least one valid pixel after resizing. IDs 0–3 are soil, bedrock, sand and large rock. Ignore 255, other out-of-range IDs, the rover and areas marked beyond 30 m. Image and mask filenames are in the [split manifest](../outputs/mars-files.csv). The [UTC dates](dates.csv) are derived from the nine clock digits after the camera prefix using SPICE spacecraft −76, partition 1, zero fractional ticks and [MSL_76_SCLKSCET.00020.tsc](https://naif.jpl.nasa.gov/pub/naif/MSL/kernels/sclk/MSL_76_SCLKSCET.00020.tsc) with [naif0012.tls](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/lsk/naif0012.tls). They are clock estimates.

## Training and evaluation

Downsample grayscale frames to 256 × 256 with box averaging and masks by nearest neighbor. Sample up to 1,200 labeled pixels per training frame with seed 42. Fit 48 Extra Trees to intensity, vertical position, gradient and local texture at three scales. Smooth probabilities over 7 × 7 neighborhoods and take the top class. No expert examples were used for training or tuning. No hyperparameter search was run. The code rejects duplicate image filenames, though nearby frames may be correlated.

| Pooled over 24 frames | Soil | Bedrock | Sand | Large rock | Macro mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| IoU | 57.31% | 53.78% | 31.06% | 0.00% | **35.54%** |

Compute intersection over union from the pooled confusion matrix (true rows, predicted columns), then average across classes with a nonempty union. All four occur. Only one frame contains labeled large rock after masking, totaling 110 pixels. The sample is small and ordered, so class performance may differ on other sites.

Two illustrative frames were picked after evaluation. [NLB_577090033](../outputs/carousel/mars.png) captures much of the central bedrock and a lower sand patch. [NLA_602665055](../outputs/mars-failure.png) shows annotated soil often predicted as sand. Similar grayscale textures and uneven illumination may contribute. The figures give labeled-pixel agreement for one frame each, a different metric from mean IoU. Unscored pixels are dimmed on both maps. The rover panel alone has a contrast stretch for display.

Images and annotations courtesy of NASA/JPL-Caltech and AI4MARS contributors. The predictions were generated here. No illustrative NASA example was substituted.
