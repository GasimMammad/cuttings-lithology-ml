# v12 notes for the two sheets (frozen 6 Dec 2026 before reading; written from the two legends and the sheet headers only)

Follow reader_rules.md (general rules and the addendum for the deeper sheets), with these notes. Where they differ, these notes win, because each sheet has its own legend.

## 34/8-1 (Exlog 1985, Norsk Hydro, 1:500; file 34_8-1_E1_*)
- A 1-bit scan marked "Poor Quality Original". It has speckle, and a dense dotted grid printed inside the column.
  - The printed grid (one vertical line every 10 %, a horizontal line every metre or two, small dots along them) is not a pattern.
  - Sand dots sit one per cell inside their own stripe, bounded by heavy vertical lines.
  - Loose specks are scan noise.
- Legend (`legend.png`, each symbol is the right-hand box):

  | Pattern | Class |
  |---|---|
  | long dashes (clay); short dashes (shale) | `clay` |
  | a dash-dot line | `silt` |
  | a dot above a short dash | `ssst` |
  | dots only | `sand` |
  | a small circle | `sand` (conglomerate; say so in the notes) |
  | bricks (limestone); "Z" or slanted bricks (dolomite) | `carb` |
  | "~" | `marl` |
  | "v" | `tuff` |
  | solid black | `coal` |
  | a single "/" (anhydrite); "^" (chert); "X" (igneous); a hooked corner (halite) | `other` |
- The right-hand "LITHOLOGY DESCRIPTION AND REMARKS" text and the CALCITE/DOLOMITE % track are outside the column. Ignore them.

## 34/8-4 S (Exlog 1990, Norsk Hydro, 1:500; file 34_8-4S_*)
- Legend (`legend.png`):

  | Pattern | Class |
  |---|---|
  | claystone: "T" marks | `clay` |
  | silt and siltstone: groups of parallel slanted strokes "//" | `silt` |
  | sand and sandstone: dots | `sand` |
  | bricks (limestone); slanted bricks (dolomite) | `carb` |
  | "~" | `marl` |
  | "V" (volcanics) | `tuff` |

  Anything else is `other`. This legend has no anhydrite, so on this sheet slanted strokes are silt.
- Faint fold creases cross the column. They are not block boundaries.
- Where the column has no drawing, use `"mask:no_returns"`.
- The REMARKS text and the MgCO3/CaCO3 track are outside the column. Ignore them.

## Both sheets
- Cored intervals: follow the addendum ("mask:core" only where no percentages are drawn).
- The last tile of each well runs a few metres below total depth (3610 m; 4150 m). Below total depth, write `"mask:no_sample"`.
