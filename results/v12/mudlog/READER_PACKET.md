# READER PACKET: mud-log tiles for 34/8-1 and 34/8-4 S

Prepared 6 Dec 2026. Scripts: `geometry_v12.py` (calibration, gate G1), `tiles_v12.py` (tiles). Method as in v7 (54/55): comb tracker of the printed grid lines chained to a pixel-to-depth table from one anchor read by eye; 40 m tiles with a depth ruler (red, left, every 5 m; green = limits of the 40 m to read) and a 0-100 % ruler (blue, top and bottom, guide lines every 10 %). 0 % = left border and 100 % = right border of the cuttings-lithology column, as in v7. Cuttings content was not read or transcribed by the preparing agent. Depths are MD below RKB.

Tile and calibration files are under `~/sinkite_ml_work_v2/v12/mudlog/`: `tiles/<well>/`, `calib/<sheet>_depth_table.csv` (y px, depth m, detected flag), `calib/<sheet>_G1.png` (contact sheet), `calib/<sheet>_G1_check.csv` (printed vs computed, all labels).

## Which sheet to read

| Well | Use as THE cuttings-lithology column | Overlapping re-plot (cross-check only) | No cuttings-lithology column, not tiled |
|---|---|---|---|
| 34/8-1 | ENCL_1 (1:500, tiles `34_8-1_E1_*`) | ENCL_2 and ENCL_3 (1:1000 plots, tiles `34_8-1_E2_*`, `34_8-1_E3_*`); both cover the same depths as ENCL_1, so every interval is tiled three times | ENCL_4 (plan view), ENCL_5 (bit performance plots, narrow per-bit-run LITHOLOGY strips with no % axis), ENCL_6 (gas ratio composite; right-hand strips are gas/condensate/oil/residual oil, not lithology) |
| 34/8-4 S | the single sheet (tiles `34_8-4S_*`) | none | none |

Readers must NOT use: the text column "LITHOLOGY DESCRIPTION AND REMARKS" (E1 right side) and "REMARKS" (4 S), the "CALCITE % / DOLOMITE %" (E1) and "MgCO3 / CaCO3 %" (4 S) tracks, and, if an independent reading is wanted, the 1:1000 LITHOLOGY columns of E2/E3 (a re-plot of the same data at coarser scale; the drawn column is empty over several intervals where E1 has drawing, so it is not a complete record).

## 34/8-1  (Norsk Hydro, wildcat, Treasure Scout semi-sub; Exlog formation evaluation log, "EXLOG SUITE" family, same family as 34/7-10 and 34/7-9)

Spud 12 Nov 1985; log 12/11/85 to 28/01/86; log interval 348.5-3610 m (RKB-MSL 23.0 m, RKB-seabed 348.5 m; "all depths recorded in metres below RKB"); TD 3610 m.

### ENCL_1: Formation Evaluation Log, 1:500, 2362 x 57646 px, 200 dpi, 1-bit scan ("Poor Quality Original" printed on the sheet)
- Header scale text reads "1:5000 UNIT 505"; measured 15.83 px/m at 200 dpi = 1:500 (the printed 5000 is a typo or a misprint; the 10 m grid lines are 158.25 px apart, i.e. 15.8 px/m). No scale change along the sheet.
- Percentage cuttings-lithology column: yes, "CUTTINGS LITHOLOGY", x about 550-760 px at the top of the sheet (left border 518-571 px along the sheet; the page drifts sideways by up to about 35 px and the tiles follow the borders). Depth track x 470-550.
- Depth range: plot axis labelled from 300 m; cuttings log 348.5-3610 m; tiled 320-3640 m (83 tiles). The last tile 3600-3640 contains 3610-3640 m below TD.
- Legend (header "LITHOLOGY SYMBOLS", black and white print, no colours): limestone (brick pattern), dolomite (brick with slashes, Z), anhydrite and gypsum (diagonal slashes), halite, coal and lignite (solid black bar), clay (dashes, box right), shale (dashes), silt and siltstone (dash-dot), silty sandstone, sand and sandstone (dots), conglomerate (circles), chert (carets), igneous undifferentiated (X), tuff (V), marl (tilde), one blank box.
- Second lithology column: none on this sheet; the right-hand "LITHOLOGY DESCRIPTION AND REMARKS" is free text (not to be used).
- Tiles: 83 tiles of 40 m, every interval 320-3640 m contiguous, files `tiles/34_8-1/34_8-1_E1_<top>-<base>.png` (e.g. `34_8-1/34_8-1_E1_0320-0360.png`); index with column x-range per tile and ink fraction: `tiles/index.csv`.
- Calibration anchor: line at y 2351 px = 300 m (label "300m"). Tracked 327 lines in 350-3610 m, 99 % detected (undetected 1450, 1650, 2350 m; checked against the other tracks, within 0.3 m). Spacing 149-161 px per 10 m, median 158.25.

| printed label (m) | computed depth at label centre (m) | deviation from sheet's label convention (m) |
|---|---|---|
| 400 | 401.08 | +0.00 |
| 1000 | 1000.98 | -0.10 |
| 2400 | 2401.78 | +0.70 |
| 3000 | 3001.08 | +0.00 |
| 3500 | 3501.05 | -0.03 |
| 3600 | 3601.52 | +0.44 |

Label ink centre sits +1.08 m below the line on this sheet (the labels end in "m" and are not centred on the line; this is the sheet's convention). Deviation from that convention: max 1.11 m, 95 % within 0.70 m over 28 labels (ink-box noise); by eye at 400, 1000, 1700, 2400, 3000, 3500 m the label is centred on the line to within about 0.3 m. Contact sheet: `calib/34_8-1_E1_G1.png`.

### ENCL_2: Offline plot, scale of 1:1000 (ROP, FOB, RPM, torque, total gas, LITHOLOGY), 2192 x 27427 px, 200 dpi
- Measured 7.91 px/m. Axis 300-3650 m, depth labels every 50 m, heavy lines every 50 m (comb step 50 m).
- "LITHOLOGY" column with printed 0-100 axis at the far right, x about 1977-2122 (about 1942-2003 on the left border further down: drift up to 35 px). Dotted/dashed fill patterns; no legend on this sheet (use the ENCL_1 legend).
- Scan is skewed: label side and column side of the same line differ by 0 to 7 px (up to 0.9 m); the table is calibrated on the column side (x 1960-2192); the label side is checked separately.
- Tiles: 83 tiles of 40 m, every interval 320-3640 m contiguous, files `tiles/34_8-1/34_8-1_E2_<top>-<base>.png` (e.g. `34_8-1/34_8-1_E2_0320-0360.png`); index with column x-range per tile and ink fraction: `tiles/index.csv`. Tiles with no drawing in the column (ink below 2 %): 320-440, 1200-1840, 1960-2400, 2440-2480, 2640-2760, 3000-3040 m (the column is empty there, not a failure of the tiling).

| printed label (m) | computed depth at label centre (m) | deviation from sheet's label convention (m) |
|---|---|---|
| 500 | 499.94 | +0.06 |
| 1200 | 1199.68 | -0.19 |
| 2600 | 2600.06 | +0.19 |
| 3200 | 3199.87 | +0.00 |
| 3600 | 3599.87 | +0.00 |

Label centre minus line (label-side chain): median -0.13 m, max deviation 0.44 m, 95 % within 0.33 m, 29 labels. Contact sheet `calib/34_8-1_E2_G1.png` (left panel labels, right panel column, each with the predicted line).

### ENCL_3: Offline plot, scale of 1:1000 (DXC, HXB, Known & ECD, temperature out, bulk density, LITHOLOGY), 2192 x 27425 px
- Same format as ENCL_2, 7.90 px/m, 300-3650 m, LITHOLOGY 0-100 column x about 1992-2134 (1972-1995 left border down the sheet).
- Tiles: 83 tiles of 40 m, every interval 320-3640 m contiguous, files `tiles/34_8-1/34_8-1_E3_<top>-<base>.png` (e.g. `34_8-1/34_8-1_E3_0320-0360.png`); index with column x-range per tile and ink fraction: `tiles/index.csv`. Tiles with no drawing in the column: 320-440, 1200-1840, 1960-2080, 2120-2280, 2320-2400, 2440-2480, 2640-2760, 3000-3040 m.

| printed label (m) | computed depth at label centre (m) | deviation from sheet's label convention (m) |
|---|---|---|
| 500 | 499.81 | -0.13 |
| 1200 | 1200.06 | +0.13 |
| 2000 | 2000.38 | +0.44 |
| 2600 | 2600.19 | +0.25 |
| 3200 | 3200.06 | +0.13 |
| 3600 | 3600.00 | +0.06 |

Label centre minus line: median -0.06 m, max deviation 0.44 m, 34 labels. Contact sheet `calib/34_8-1_E3_G1.png`.

Overlap: ENCL_1, ENCL_2 and ENCL_3 all cover 320-3640 m, each fully tiled.

## 34/8-4 S  (Norsk Hydro, wildcat, Maersk Jutlander semi-sub; Exlog "Formation Evaluation Log" with HYDRO logo, deviated well)

### 34_8-4_S_MUD_LOG_MD_PLOT_1: Formation Evaluation Log, Scale 1:500, 3688 x 94718 px, 300 dpi, 8-bit grey scan
- Spud 5 Dec 1990; log 05/12/90 to 26/03/91; log interval printed 332-4150 m; "total depth 4150.0 m / PB 3258.0 m" as printed (RKB-MSL 23.0 m, RKB-seabed 332 m, "returns to seabed" at spud). Depths are MD (file is an MD plot; depth track labelled every 50 m, grid lines every 5 m).
- Measured 23.60 px/m (118.0 px per 5 m, spacing 115-121 px, no scale change). Calibration anchor y 3214 px = 350 m. 764 lines tracked in 332-4150 m, 100 % detected.
- Percentage cuttings-lithology column: "CUTTINGS LITHOLOGY", x about 966-1203 (width 236 px, drifts to 950-983 for the left border further down; tiles follow it). Depth track left of it.
- Legend as printed (black and white): limestone (brick), dolomite (brick with slashes), volcanics (V), marl (tilde), claystone (T symbols), silt and siltstone (diagonal slashes), sand and sandstone (dots); blank boxes. Also printed in the header: casing seat, cored interval, unrecovered, sidewall core, test interval, wireline log run/test symbols.
- Second lithology column: none. The "REMARKS" column is text; "MgCO3 / CaCO3 %" is a carbonate track (do not use).
- Drawn column present from about 1162 m to 4152 m. Tiles 320-1160 m have an empty column (riserless top hole, "returns to seabed"; casing 18 5/8 at 1164 m); they are included for completeness. Tile 4120-4160 includes 4150-4160 m below TD.
- Tiles: 96 tiles of 40 m, every interval 320-4160 m contiguous, files `tiles/34_8-4_S/34_8-4S_<top>-<base>.png` (e.g. `34_8-4_S/34_8-4S_0320-0360.png`); index with column x-range per tile and ink fraction: `tiles/index.csv`.
- Scan problems: horizontal fold creases (faint white or grey lines crossing the column, e.g. near 1500, 2300, 2400 m); the whole page drifts sideways by about 30 px; a registration stamp and a pen-drawn outline in the header only (no effect on the plot).

| printed label (m) | computed depth at label centre (m) | deviation from sheet's label convention (m) |
|---|---|---|
| 400 | 399.77 | +0.13 |
| 1000 | 999.72 | +0.08 |
| 1600 | 1599.56 | -0.08 |
| 2200 | 2199.64 | +0.00 |
| 2800 | 2799.62 | -0.02 |
| 3400 | 3399.64 | +0.00 |
| 4000 | 3999.64 | +0.00 |
| 4100 | 4099.60 | -0.04 |

Label centre minus line: median -0.36 m (label sits slightly above the line by convention), max deviation from that 0.13 m, over 38 labels. Chain checked on a second x-range (ROP track): median offset 0.2 m, 5-95 % within about 0.25 m. Contact sheet `calib/34_8-4S_G1.png`.

## Calibration summary (worst case)

Worst error in depth after allowing for each sheet's label convention: E1 up to 0.5 m by eye (1.1 m by automatic ink box); E2 and E3 0.44 m; 4 S 0.13 m. Independent chains in a second x-range agree within about 0.35 m (E1, 4 S). Anchors: E1 (y 2351 = 300 m), E2 (y 304 = 300 m), E3 (y 277 = 300 m), 4 S (y 3214 = 350 m).

## Problems that affect reading
- E1 is a 1-bit scan of a "poor quality original": speckle and a dense dotted grid inside the column; the minor grid (blue ruler lines are the aid, the black dots are paper grid).
- E2/E3: the lithology column is a coarse (1:1000) re-plot; it is empty over 320-440, 1200-1840, 1960-2400, 2440-2480, 2640-2760, 3000-3040 m where E1 has drawing, so do not treat E2/E3 as a second independent reading; at 7.9 px/m a tile is only about 350 px of sheet before enlargement.
- 4 S: tiles 320-1160 m are blank by design; page drift and fold creases as above.
- 34/8-4 S is deviated: depths are MD. No TVD is printed on the plot; nothing was converted.
- No sheet has a gap in the depth track or a scale change; the sheets E2/E3 end at about 3650 m, ENCL_1 at TD 3610 m.
