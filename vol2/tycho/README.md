# 05 · Rebuild a Moon Crater in 3D

**Real run.** [Oblique render](../../outputs/carousel/vol2/05-tycho/hero.png) · [Transect locator](../../outputs/carousel/vol2/05-tycho/locator.png) · [Profile](../../outputs/carousel/vol2/05-tycho/profile.png) · [Native-scale PLY](../../outputs/carousel/vol2/05-tycho/tycho.ply)

Run `python -m vol2.tycho.run` after [setup](../README.md). Use the [NASA CGI Moon Kit](https://svs.gsfc.nasa.gov/4720/), LRO LOLA floating-point ldem_64.tif, 23,040 × 11,520, 64 samples per degree, centered on longitude 0°. Credit NASA GSFC Scientific Visualization Studio, LRO LOLA, Ernie Wright and Noah Petro. The separate [reference photo and NASA measurements](https://science.nasa.gov/resource/tycho-craters-central-peak-on-the-moon/) are credited to NASA Goddard/Arizona State University. That photograph is never used to derive elevation.

The inspected TIFF has uncompressed little-endian 32-bit samples, one row per strip starting at byte 8. Retrieve rows 8360–8709 via HTTP Range and verify the exact strip hash before reading columns 10560–11031. Heights are kilometers from the 1737.4 km reference sphere. A local tangent grid centered at 43.37° S, 11.32° W uses longitude spacing corrected by cosine latitude. The 472 × 350 grid has approximately 344 m east–west and 474 m north–south spacing. Open the PLY in a mesh viewer. Its x, y and z are in kilometers and share one scale.

The render projects a resampled height surface with oblique illumination, horizon shadows and **2.6× vertical exaggeration**. Interpolation adds no measured resolution. The locator line marks the east–west summit section. The physical measurements use the original samples.

| Quantity | This grid | Approximate NASA reference |
| --- | ---: | ---: |
| Central relief | 2.19 km | 2 km |
| Width along profile | 88.17 km | 82 km diameter |

The highest sample within 8 km of center was −1.057 km. Subtracting the median floor elevation in a 12–25 km annulus (−3.250 km) gives 2.193 km. The width uses the highest sample in each 32–49 km radial band on the summit row. One section can catch high terrain outside the nominal rim. Rim selection, uneven terrain, the local approximation and grid spacing all affect agreement. The ~6 km difference calls for care when using the width. [Raw profile](../../outputs/carousel/vol2/05-tycho/section.csv) · [Metrics](../../outputs/carousel/vol2/05-tycho/metrics.json)
