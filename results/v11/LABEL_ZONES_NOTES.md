# v11 label zones, blind wells 34/8-1 and 34/8-4 S (2 Dec 2026)

Blinding kept: no XRF, ANALYSIS or photo file opened.

## Tops (m MD RKB, FactPages; completion report agrees within 1 m)

| | 34/8-1 | 34/8-4 S |
|---|---|---|
| Nordland | 349 | 332 |
| Utsira | 1090 (report 1091) | 1071 |
| Hordaland | 1136 | 1108 |
| Rogaland = Balder | 1826 | 1819 |
| Sele | not split ("Lista/Sele" 1874) | 1862 (report 1861.5) |
| Lista | 1874 | 1875 (report 1874.5) |
| Shetland | 2006 | 2030 |
| Base Cretaceous (top Viking) | 2764 | 2902 |

PDF group lines match within 1 m. The 34/8-4 S report adds an "Oligocene/Eocene sandstone" 1488-1635 m ("1488-1552 entirely sands"; 1620-1635 calcite-cemented). MD = TVD to 1819 m.

## Shoes (Sodir casing table)

34/8-1: 30" 437, 20" 903, 13 3/8" 1754, 9 5/8" 2379, 7" liner 3610.
34/8-4 S: 30" 417, 18 5/8" 1146, 13 3/8" 2161, 9 5/8" 3662.

Through-casing GR reads low: 34/8-1 44-53 above 1754 vs 60-69 below (the composite holds such pieces at 1735-1754 and 2358-2379); 34/8-4 S 38-46 inside 18 5/8" vs 57-64 below.

## 34/8-4 S: Tertiary labelled

GR source: DIL-LSS-GR composite, which equals run 1_2 (1134-2162) at 100% of samples 1150-2030 m. MWD GRC was rejected (130-180 API, a different scale), and HYB `HGR` is not in GR_ALIASES.
- `r1_2_hordaland` 1155-1815: starts 9 m below the 18 5/8" shoe and stops at Balder.
- `r1_2_sele_lista` 1863-2027: starts at the Balder base and stops at top Shetland. Balder 1819-1862 is excluded (it reads 50-56 API).
- Sand anchor 1522-1550: the blocky interior of the operator sandstone. Median 52.2 API (P10-P90 49.0-54.5), gauge hole.
- Shale anchor 1320-1435: Hordaland claystone. Median 69.4 API (P10-P90 63.7-74.9).
- Run 1_1 (417-1122): no zone. It has no Hordaland or Lista claystone, and the Utsira (43-46 API) is within 10 API of the Nordland.

## 34/8-1: no Tertiary labels; Jurassic labelled (34/8-3 model)

No open-hole Tertiary run has a clean sand: run 1 (437-928) Nordland 61-77 API; run 2 (903-1752) P5 65 API, Utsira 87-98 (silty mudstone, Bulletin 10), thinnest lows ~57 at 1430-1439; run 3 (1754-2379) lows only in Balder.

This matches 34/8-3 and 34/8-3 A. GR source: raw run ISF-LSS-GR-5 (2733-3618 m, open hole). The composite switches from run 4 to run 5 at ~2905 m, between Etive and Drake, so it was not used.
- Sand anchor: Etive 2866-2882, median 54.2 API (P10-P90 48.0-60.4).
- Shale anchor: Drake 2990-3028, median 105.2 API (P10-P90 96.3-114.1).
- Zones: Tarbert 2769-2801, Etive 2853-2898, Dunlin 2983-3322, Statfjord 3326-3415.
- Excluded: Draupne 2764, Ness 2803-2851 and Rannoch 2900-2980.

## Checks run on log samples (not photos)

`anchored_endmembers` and the Vsh cut-offs (sand < 0.3, clay > 0.6) applied to the log samples:
- 34/8-4 S: Hordaland 20% sand / 55% clay; Sele-Lista 15% / 54%. Sand stable over ±3 m occurs only at 1491-1500, 1526-1549 and 1624-1632 (operator sandstone); none in Lista.
- 34/8-1: Etive 92% sand; Statfjord 84%/9% clay; Dunlin 9%/58%.

## Risks

1. The 34/8-4 S contrast is small: 17 API, against the rule's minimum of 10. KCl mud and the large hole compress GR. The mixed band is 57-62 API, so Lista lows of 56-58 API lie close to the sand cut.
2. The 1622-1633 sand is cleaner (44 API) but thin and calcite-cemented (the cement lowers GR). As the anchor it would turn the 1488-1550 sand mostly "mixed".
3. Etive is heterogeneous (P90 60 API), and Tarbert is mostly mixed.
4. 34/8-4 S Jurassic and Triassic are unlabelled (Brent there is only Rannoch and Broom; Lunde is outside the model).
