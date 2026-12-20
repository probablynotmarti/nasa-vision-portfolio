# Where did surface water spread?

Run `python -m flood.export` at the repository root. The largest visible changes follow the Jacuí delta and extend into the eastern floodplain near Canoas, north of Porto Alegre. The map measures newly detected surface water within this crop. It cannot establish flood depth, building damage or the full extent of inundation.

## Inputs and grid

[NASA HLS](https://hls.gsfc.nasa.gov/data-products/) Sentinel-2 S30 v2.0, tile T22JDM, contains modified Copernicus Sentinel data (2024). The command fetches B04, B03, B02, B11 and Fmask GeoTIFFs for each scene from the [Planetary Computer mirror](https://planetarycomputer.microsoft.com/dataset/hls2-s30). To prefill the cache, download each linked STAC item's assets as `data/flood/<scene>.<band>.tif`.

- 21 April 2024 · [HLS.S30.T22JDM.2024112T133151.v2.0](https://planetarycomputer.microsoft.com/api/stac/v1/collections/hls2-s30/items/HLS.S30.T22JDM.2024112T133151.v2.0)
- 6 May 2024 · [HLS.S30.T22JDM.2024127T133149.v2.0](https://planetarycomputer.microsoft.com/api/stac/v1/collections/hls2-s30/items/HLS.S30.T22JDM.2024127T133149.v2.0)

All ten rasters must have the same transform, size and CRS. Both dates use the same 1,470 × 480 window at 30 m, from column 1580 and row 195. Bounds in the product's EPSG:32622 grid are (447360, −3320250, 491460, −3305850). The negative northings are intentional. Matching grids need no resampling. The date panels share a fixed RGB stretch. Gray on the result means excluded on either date.

## Baseline and comparison

Reject missing or negative reflectance, a zero denominator and Fmask bits 0–4 (cirrus, cloud, adjacency, shadow and snow). A pixel counts as new when (green − SWIR1) / (green + SWIR1) changes from ≤0 to >0. This conservative mask also removes some sediment-rich and cloud-adjacent water. Of 705,600 pixels, 440,153 passed both dates and 159,208 were flagged, roughly 143.3 km² of pixel footprints.

The [NASA JPL ARIA and OPERA event service](https://gis.earthdata.nasa.gov/portal/rest/services/DISASTERS_EX2602_202405_FLOOD_BRAZIL/EX2602_opera_dswx_hls/MapServer) supplies DSWx-HLS v1 mosaics for 20240421T1331 and 20240506T1329. We request layers 1 and 2 at the exact HLS bounds and dimensions, then derive gain from class 0 to open or partial water (1 or 2). Unknown colors, cloud/shadow and snow/ice/sediment are excluded. OPERA also uses HLS, so this measures **reference agreement**. No independent accuracy claim is possible.

The service renders class 0 and no-data as transparent. Inside this mosaic we interpret transparent pixels with valid HLS as land. The service's identify endpoint confirmed class 0 on both dates at [12 distributed locations](spot-checks.txt) (x,y, decoded April and May classes, returned values). Internal gaps could still bias the estimate. The numbers below depend on that assumption.

| Shared pixels | Both flag gain | MNDWI only | OPERA only | Neither |
| ---: | ---: | ---: | ---: | ---: |
| 438,391 | 148,540 | 10,501 | 29,133 | 250,217 |

Overall agreement was **90.96%**. Gain IoU was **78.94%**, dividing shared gain by all pixels flagged by either method.

[Close-up](../outputs/flood-detail.png) · [Disagreement](../outputs/flood-disagreement.png)

In the lower center of the detail, the orange band borders a cyan patch. Only MNDWI flags that band. Mixed shoreline pixels or wet soil could push the index just above zero. The pink fringes show the reverse, which can occur where OPERA includes partial water. These are plausible explanations, not verified causes. All imagery here comes from the named HLS scenes and the OPERA comparison. No MODIS example was used.
