# 04 · Tracking an Asteroid’s Close-Up

**Real run.** [Triptych](../../outputs/carousel/vol2/04-dart/hero.png) · [Area curve](../../outputs/carousel/vol2/04-dart/curve.png) · [Manual comparison](../../outputs/carousel/vol2/04-dart/check_724.png)

Run `python -m vol2.dart.run` after [setup](../README.md). Input is [NASA SVS replay 31194](https://svs.gsfc.nasa.gov/31194/), dart_impact_replay_1080p25.mp4, NASA/Johns Hopkins APL. The [mission context](https://www.nasa.gov/missions/dart/darts-final-images-prior-to-impact/) identifies the smaller moonlet as Dimorphos. The larger body at lower left is Didymos. For native observation times see [PDS DRACO calibrated v3](https://pds.nasa.gov/ds-view/pds/viewCollection.jsp?identifier=urn%3Anasa%3Apds%3Adart%3Adata_dracocal&version=3.0). Only the edited replay is used here.

A trial beginning at frame 350 lost the target when the framing shifted at 399. Restart on the stable segment at frame 450. All indices are zero-based. Keep the same 1024 × 1024 crop at (448, 28) and seed a 45-pixel radius disk around the manually identified moonlet center. Threshold grayscale at 32 and close gaps with a 9 × 9 kernel. Select the filled external contour with greatest intersection over union with the previous mask. Stop below 0.08 overlap or within two pixels of a border.

The filled, illuminated footprint increased from 0.276% to 49.30% of the crop across 279 measured replay frames. The outline clipped at 729. The late boulder frame 850 is context only. [Frame series](../../outputs/carousel/vol2/04-dart/area.csv) includes repeats inherent in the edit. There is no inference of physical growth, approach speed or distance.

Three rough polygons were traced on unannotated 360-pixel previews and rescaled to the analysis grid. Manual outlines are cyan and tracking contours are orange. IoU was 0.893 at 600, 0.903 at 680 and 0.908 at 724, **0.901 mean**. These are sparse self-checks. Thresholding misses shadowed edges and filling contours can bridge dark gaps. [Metrics](../../outputs/carousel/vol2/04-dart/metrics.json)
