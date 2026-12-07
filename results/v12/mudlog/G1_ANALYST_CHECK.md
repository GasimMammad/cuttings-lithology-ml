# G1 analyst check (6 Dec 2026; depth-label track only, x < cuttings column; no lithology read)

Measure: the computed depth table against the printed grid line each depth label marks.
The automatic ink-box offset (calib/*_G1_check.csv) includes a constant per-sheet label-placement offset
(E1 +1.08 m: labels are rotated and run downward from ~2 m above their line); deviations are taken from that median.

- 34/8-1 ENCL_1: automatic deviations within ±0.70 m except 3300 m (−1.11 m; label printed without "m" and cut at the top).
  By eye (3x crops, computed line drawn): at 800, 1000, 1700, 2400, 3300, 3500, 3600 m the computed line lies on the heavy 100 m grid line (< 0.1 m).
  The automatic check dropped 1400–1900 m (labels printed in the opposite orientation); by eye at 1400, 1500, 1600, 1800, 1900 m the depth ticks sit on the computed line within ~0.3 m.
  Checked labels: every 100 m from 400 to 3600 m -> no bag (440–3610 m) is > 100 m from a checked label. PASS.
- 34/8-1 ENCL_2, ENCL_3: not used (ENCLOSURE_TABLE.md).
- 34/8-4 S: 38 labels 400–4100 m, deviations ≤ 0.13 m from the sheet convention (−0.36 m); gaps ≤ 100 m; last bag 4150 m is 50 m from 4100. PASS.
Crops: scratchpad e1_labels.png, e1_out.png, e1_gap.png (not kept).
