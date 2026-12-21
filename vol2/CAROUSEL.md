# Seven-slide carousel · 5 computer vision projects using real NASA data

[All seven PNGs](../outputs/carousel/vol2/slides) · [Asset contact sheet](../outputs/carousel/vol2/contact.jpg) · [Source images](../outputs/carousel/vol2/sources.jpg) · [Complete credit ledger](../outputs/carousel/vol2/assets.csv)

These are real experiments with original outputs. The neutral backgrounds are placeholders for personal photographs. Keep the results and labels together when resizing. All previews are 1080 × 1350. The thin formulas and highlighted Python are decorative details. Use the separate high-resolution transparent PNGs to feature them prominently.

## 01 · Cover

**5 COMPUTER VISION PROJECTS**
**using real NASA data**

[Preview](../outputs/carousel/vol2/slides/01-cover.png). Use the angled ISS/Landsat pair, close-up of the storm eye, five-tile Webb strip and oblique lunar relief. Leave the lower left clear for Python / OpenCV / PyTorch and the title.

Alternate hook to test — **WHAT CAN YOU BUILD WITH NASA DATA?**
5 computer vision projects for your portfolio

## 02 · 1. GeoGuessr from Space

> Can you line up two views of Manila taken two years apart? I marked landmarks by hand, then used Python to align the bay and the Pasig River.

**Skills** · Feature matching · RANSAC · Perspective transforms

[Preview](../outputs/carousel/vol2/slides/02-manila.png) · [hero](../outputs/carousel/vol2/01-manila/hero.png) · [alignment](../outputs/carousel/vol2/01-manila/alignment.png) · [landmarks](../outputs/carousel/vol2/01-manila/landmarks.png) · [method](../outputs/carousel/vol2/01-manila/method.png) · [equation](../outputs/carousel/vol2/01-manila/equation.png) · [code](../outputs/carousel/vol2/01-manila/code.png)

Lead with the linked photographs. Inset the registered shoreline at lower right. Keep the assisted label. The automatic search rejected every city. Four check landmarks had 15.54 px median error after assisted registration.

**Code** · [vol2/manila/run.py](manila/run.py) · transparent crop L66–69 · [editor screenshot L65–74](manila/run.py#L65-L74) · [Sources, evaluation and limitations](manila/README.md)

## 03 · 2. Google Lens for Galaxies

> Pick a curved streak in Webb’s first deep field. I searched 508 crops for similar shapes. One hit was a bright oval without a clear arc.

**Skills** · Segmentation · Embeddings · Similarity search

[Preview](../outputs/carousel/vol2/slides/03-webb.png) · [hero](../outputs/carousel/vol2/02-webb/hero.png) · [neighbors](../outputs/carousel/vol2/02-webb/neighbors.png) · [brightness](../outputs/carousel/vol2/02-webb/brightness.png) · [rotation](../outputs/carousel/vol2/02-webb/rotation.png) · [method](../outputs/carousel/vol2/02-webb/method.png) · [equation](../outputs/carousel/vol2/02-webb/equation.png) · [code](../outputs/carousel/vol2/02-webb/code.png)

Keep the gold square and magnified arc together. The leftmost tile is the query. The four results run to its right. Rotation recovered 11 of 12 originals first. Crop 507 failed at rank one. Similar appearance cannot identify the same galaxy.

**Code** · [vol2/webb/run.py](webb/run.py) · transparent crop L44–47 · [editor screenshot L43–57](webb/run.py#L43-L57) · [Sources, evaluation and limitations](webb/README.md)

## 04 · 3. Hurricane Wind Estimator

> Can one infrared image tell you how fast the wind is blowing? I tested my model on 10 unseen storms. It underestimated this one at its peak.

**Skills** · CNNs · Regression · Grouped validation

[Preview](../outputs/carousel/vol2/slides/04-wind.png) · [hero](../outputs/carousel/vol2/03-wind/hero.png) · [curve](../outputs/carousel/vol2/03-wind/curve.png) · [all-storms](../outputs/carousel/vol2/03-wind/all-storms.png) · [method](../outputs/carousel/vol2/03-wind/method.png) · [equation](../outputs/carousel/vol2/03-wind/equation.png) · [code](../outputs/carousel/vol2/03-wind/code.png)

Use all three frames above the curve. A, B and C are recorded data points for the same storm. The ridge model scored 14.67 kn RMSE against 24.90 kn for the training mean. At +79 h it estimated 118.09 kn against 140 kn.

**Code** · [vol2/wind/run.py](wind/run.py) · transparent crop L20–23 · [editor screenshot L12–25](wind/run.py#L12-L25) · [Sources, evaluation and limitations](wind/README.md)

## 05 · 4. Tracking an Asteroid’s Close-Up

> Watch Dimorphos fill the frame as DART gets closer. I stopped measuring when the outline hit the edge. The last shot shows the surface.

**Skills** · Video processing · Contours · Object tracking

[Preview](../outputs/carousel/vol2/slides/05-dart.png) · [hero](../outputs/carousel/vol2/04-dart/hero.png) · [curve](../outputs/carousel/vol2/04-dart/curve.png) · [check_724](../outputs/carousel/vol2/04-dart/check_724.png) · [method](../outputs/carousel/vol2/04-dart/method.png) · [equation](../outputs/carousel/vol2/04-dart/equation.png) · [code](../outputs/carousel/vol2/04-dart/code.png)

Retain both labels on the silhouette and surface frames. End the orange curve before clipping. At frame 729 the outline clipped. Mean IoU was 0.901 on three manual polygons.

**Code** · [vol2/dart/run.py](dart/run.py) · transparent crop L72–77 · [editor screenshot L65–78](dart/run.py#L65-L78) · [Sources, evaluation and limitations](dart/README.md)

## 06 · 5. Rebuild a Moon Crater in 3D

> How high is Tycho’s central peak? I turned NASA elevation data into a 3D mesh. My profile puts the summit 2.19 km above the floor.

**Skills** · Height maps · 3D geometry · Scientific visualization

[Preview](../outputs/carousel/vol2/slides/06-tycho.png) · [hero](../outputs/carousel/vol2/05-tycho/hero.png) · [locator](../outputs/carousel/vol2/05-tycho/locator.png) · [profile](../outputs/carousel/vol2/05-tycho/profile.png) · [method](../outputs/carousel/vol2/05-tycho/method.png) · [equation](../outputs/carousel/vol2/05-tycho/equation.png) · [code](../outputs/carousel/vol2/05-tycho/code.png)

Float the transparent relief above the locator and gold profile. Retain the vertical scale tag. The profile measured 2.19 km of relief. Its 88.17 km width exceeds NASA’s approximate 82 km diameter.

**Code** · [vol2/tycho/run.py](tycho/run.py) · transparent crop L15–18 · [editor screenshot L12–26](tycho/run.py#L12-L26) · [Sources, evaluation and limitations](tycho/README.md)

## 07 · Personal close

**Which one should I break down on video?**
**Follow for more computer vision projects**

[Preview](../outputs/carousel/vol2/slides/07-close.png). The five real project previews stand in for account screenshots until publication is confirmed.

### Personal photo shot list

1. Desk wide, dim monitor glow and empty lower third for the cover.
2. Keyboard close-up for Manila.
3. Laptop side view for Webb.
4. Evening workspace for wind.
5. Close monitor crop for DART.
6. Low-angle laptop or second desk shot for Tycho.
7. Candid portrait or mirror selfie for the close. Add profile screenshots only after checking handles, private details and the published project link.

### Caption

I wanted to see what I could build with real NASA data while learning computer vision. I lined up two views of Manila, searched a Webb image for similar shapes, estimated hurricane winds, tracked Dimorphos and rebuilt a Moon crater in 3D. The Manila matcher needed my help, and the wind model missed the strongest part of the storm. Which one should I break down on video?

#ComputerVision #Python #MachineLearning #NASA #BuildInPublic

### Credits to carry into the post

ISS047-E-99713 courtesy of the Earth Science and Remote Sensing Unit, NASA Johnson Space Center (https://eol.jsc.nasa.gov/). Manila Landsat image by Jesse Allen, NASA Earth Observatory / USGS. Webb image from NASA, ESA, CSA, STScI. Tropical Cyclone Wind Estimation Competition Dataset v1 by Maskey, Ramachandran, Gurung, Freitag, Ramasubramanian and Miller, NASA IMPACT / Radiant MLHub, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [source](https://source.coop/nasa/tropical-storm-competition), recolored and annotated. DART replay from NASA/Johns Hopkins APL. Lunar elevation from NASA GSFC SVS / LRO LOLA. The reference Tycho photo is NASA Goddard/Arizona State University. All analysis, plots, matches and renderings are project outputs.
