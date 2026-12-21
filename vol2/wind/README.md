# 03 · Hurricane Wind Estimator

**Real run.** [Three frames](../../outputs/carousel/vol2/03-wind/hero.png) · [Held-out curve](../../outputs/carousel/vol2/03-wind/curve.png) · [All predictions](../../outputs/carousel/vol2/03-wind/all-storms.png)

Run `python -m vol2.wind.run` after [setup](../README.md). The [Source Cooperative collection](https://source.coop/nasa/tropical-storm-competition) contains Atlantic and East Pacific infrared imagery. [DrivenData](https://www.drivendata.org/competitions/72/predict-wind-speeds/page/275/) describes the full training collection of 494 storms, relative time in seconds, labels in knots and RMSE.

Join the two training CSVs on Image ID. Restrict to storms with 80 or more rows. Sample 48 IDs with seed 42 and keep 16 evenly spaced sequence indices per storm. The grouped split uses seed 42 before regression. The [complete manifest](../../outputs/carousel/vol2/03-wind/split.csv) includes IDs, time, ocean, reference wind, split and test predictions. [Metrics](../../outputs/carousel/vol2/03-wind/metrics.json) list all 38 training and 10 held-out storm IDs.

Convert the grayscale image to three identical channels and resize to 224 square. Use frozen ImageNet ResNet-18 average-pool features with a ridge regressor (alpha 100). Fit 608 frames, test 160. RMSE was **14.67 kn** versus **24.90 kn** for the training mean. This is one split with correlated frames and selection toward longer sequences. The task estimates current maximum sustained surface wind from one frame. No future information or time was used as a predictor.

The illustration uses wtz because it had the largest recorded test range. The three highlighted JPEGs are wtz_023, wtz_079 and wtz_111. At +79 hours, the observed 140 kn peak in the sample was underestimated at 118.09 kn. This is not a forecast. The same inferno lookup table maps 0–255 to color for presentation only.

Credit M. Maskey, R. Ramachandran, I. Gurung, B. Freitag, M. Ramasubramanian and J. Miller, *Tropical Cyclone Wind Estimation Competition Dataset*, v1, NASA IMPACT / Radiant MLHub. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include sampling, resizing, false color and annotated charts.
