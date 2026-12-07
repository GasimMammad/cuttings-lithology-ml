# Blinded human check of the v12 mud-log transcriptions (plan, frozen before reading)

**Why.** Two AI readers agreed almost perfectly on sand (3 differences in 243 shared intervals). That shows the reading repeats, not that it is right. A blinded human reading of a stratified sample is the most direct check of label accuracy (external review, 7 Dec 2026).

**Who and blinding.** One geoscientist (the first author) reads the tiles below.
- Before and during the reading, do not open any of these: `v12/readers/` (AI outputs), `v12/labels/`, `v12/results/`, `v12/posthoc/`, `first_break/figures/src/data/F9_*`, or the AI agreement files.
- The reader knows the published summary values, but not what any AI read on any tile. That is the blinding that matters here.
- `key.csv` gives depths only; the tile shows them anyway.

**Sample.** 27 tiles of 40 m, 1:500 mud logs of 34/8-1 (enclosure 1) and 34/8-4 S (MD plot).
- Seeded (rng 20261207) and shuffled.
- Stratified by well, by set (below base Cretaceous or Tertiary), and by whether the first AI reader saw any sand.
- Four tiles per stratum. One stratum is empty (34/8-4 S has no sand-free tile below the base Cretaceous), and one has three.
- The strata are not shown in the kit.

**How to read.**
- Follow `reader_rules.md` and `reader_rules_v12_sheets.md`, the same rules the AI readers had, with the legend of each well.
- In `answer_sheet.csv` write one row per sample block. Give `block_top_m` and `block_bottom_m` in metres from the red ruler, and percentages in the class columns, summing to 100: clay, sand, silt, carb, marl, glauc, tuff, coal, other, unread, ssst (sandstone).
- Each tile starts with one row spanning the whole tile. Copy the row to split it into blocks.
- Mark `unsure` with yes where unsure.
- Time: about one hour.

**Scoring** (`score_human_check.py`, unchanged after the freeze). The human reading is reader A and the first AI reader is reader B, on every new-well bag whose interval lies inside a read tile. Sand fraction = sand + sandstone, length-weighted over the bag interval, with at least 80% cover. The v12 G2 gates are applied unchanged:
- pooled Spearman ≥ 0.80;
- share of intervals differing by more than 20 points ≤ 0.15;
- |mean signed difference| ≤ 5 points;
- presence both ways ≥ 0.80;
- informative n ≥ 30;
- informative mean absolute difference ≤ 10 points;
- informative Spearman ≥ 0.60.

The second AI reader and the D and T sets are reported too (descriptive). Also descriptive: P1 recomputed with the human label wherever the human read the bag.

**Reading of the outcome (written now).**
- **PASS:** the AI transcription agrees with a blinded human reading of a stratified sample at the precision of the gates. The paper may say so in one sentence (Table S4).
- **FAIL:** the paper reports it. The labels are described as AI transcriptions that a human reading did not confirm, and P1 with human labels is reported beside the original. P1 stays as run; it is not re-tested.
- Either way, nothing in the frozen v12 files changes.
