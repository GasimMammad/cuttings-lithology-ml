# v11 plan: a blind test in two new wells

Status: FINAL (2 December 2026). Reviews: R1 (plan, approve with changes, all applied), R2 (code, fix then freeze, D1-D8 applied), R3 (verification: FREEZE after two small edits, applied). The SHA-256 of this file, `score_v11.py`, `extract_v11.py`, `label_zones.json`, the photo features, the casing table, the two fit sets and the Python environment are in `v11/PLAN_HASH.txt`; nothing below may change.

## Why
Every earlier result reused the same eleven wells, so none was a fresh hold-out. The DISKOS delivery of 2 December 2026 adds cuttings photographs and XRF for two wells never used in any round: **34/8-1** (1985) and **34/8-4 S** (1990), both in block 34/8 near 34/8-3. This is the first true out-of-sample test of the frozen models.

## Blinding
- Until FINAL, nobody reads, plots or summarises any XRF value of the two wells or looks at their photographs. Allowed: names, LAS headers, depth lists, counts, wireline logs, casing, tops. During inventory one attempt to print XRF CSV rows was blocked by the tool's safety check; no value was seen (INVENTORY.md).
- Prior exposure: the wireline logs of both wells were used before in the seismic well tie of the sinkite study (not cuttings, not XRF).
- Photo features are extracted before any XRF join (`extract_v11.py`); scoring is one script, `score_v11.py`, hash-logged and run ONCE in blind mode. Its first output is final and kept; any later fix is a separate, labelled run. The script writes `results/blind_started.json` (hashes of all predictions, made before the join) before reading any chemistry, saves results after each block, and refuses to start if either file exists.

## Frozen models (fitted once, on the 11 old wells only)
- Fit set: the 2,021 v7 S bags (Tertiary, shoe-masked, Si and Al > 0) of the 11 wells; training tables hashed.
- **M1, network (primary):** ResNet-50 (IMAGENET1K_V2) embeddings, per-well z, StandardScaler, PCA 32 (random_state 0), Ridge alpha 1, target z_well(log10 Si/Al) (v7 `fit_rd`).
- **M2, pixel count:** `bright_lowsat_frac` (median of 16 tiles), sign +, no fitting. Chosen on the old wells only, so the new wells test it cleanly.
- **M3, mean colour** and **M4, 15 colour and texture features (R-E):** v7 recipes, fitted on the same fit set.
- **Input scaling in the new wells:** per-well z over all Tertiary, shoe-masked W_1 bags of the well (no reference to XRF). M1: z of embeddings. M3/M4: z from the r1c1 reference tile, as `zwell_mat(E15, wells, sel, R15)`. Hash-logged before the XRF join. Bags without Si and Al > 0 are dropped afterwards, for scoring only.
- New features come from scripts 26/27/28 (repository commit b1b0842) through `extract_v11.py`.

## Gates (must pass before the blind run; otherwise stop)
- (a) 20 old W_1 photographs re-extracted by the v11 path match the stored embeddings and features (max abs diff < 1e-3). [2 December: 20 old 34/8-3 photographs re-embedded with max abs diff 0; the reviewer re-cut the same 20 photographs with `extract_v11.cut` and got identical pixels on 320 tiles and features within 4.4e-16.]
- (b) [PASSED 2 December, results/gate_b_replay.txt] `score_v11.py --replay` reproduces the v7 per-well rho and circular-shift p of all 11 LOWO folds to 3 decimals.
- (c) Every shoe that lies within the photographed Tertiary range masks at least one bag (assert). Bags masked: 34/8-1 2, 1, 1, 3 (437, 903, 1754, 2379 m); 34/8-4 S 3 and 3 (2161, 3662 m); its 417 and 1146 m shoes lie above the first photograph (1170 m) and mask none.

## Data selection (numbers fixed now)
- Photographs: W_1 only. Depths in MD throughout, as v7.
- Tertiary: depth < top Shetland Group (results/v8/sodir_group_tops.csv): **34/8-1 2006 m, 34/8-4 S 2030 m MD** (FactPages, confirmed in completion reports within 1 m).
- Shoes (CONDUCTOR, SURF.COND., INTERM.): **34/8-1: 437, 903, 1754, 2379 m; 34/8-4 S: 417, 1146 (18 5/8 in), 2161, 3662 m.** Mask 0-15 m below each. (The v4 `shoe_mask` name mapping fails for "34_8-4_S"; v11 maps names explicitly and asserts.)
- Expected Tertiary bag counts: 177 (34/8-1) and 116 (34/8-4 S). Minimum 30 per well; if a well falls below 30, P1 becomes the other well's circular p <= 0.05, labelled "one-well test".

## Primary endpoint P1 (M1)
- **Statistic:** per well, rho = `rho_kept` of `circ_null()` (script 52: 200 shifts, fractions 0.02-0.98 clipped to [10, L-10], stretches >= 30 bags), on `highpass()` with defaults (half 50 m, gap 30 m), selected bags only. `per_well_hp` rho is reported too.
- **Rule:** PASS if the Fisher combination of the two per-well circular-shift p values is <= 0.05 AND rho > 0 in both wells; otherwise FAIL. Also reported: "replicated in each well" if both p <= 0.05. Power (normal approximation, from old null SD about 0.10): at true rho 0.21, 0.88 for P1 and 0.46 for replication.
- **Prediction made in advance (not a pass rule):** MAD = median |x - median x| of `highpass(d, log10 Si - log10 Al)` (raw ratio, not z-scored) on the scored bags; compared with the per_well_hp rho, as the line was fitted. From v8 B_per_well.csv (Theil-Sen, n = 11): predicted rho = -0.108 + 15.93 x MAD, band +/- 0.19 (1.645 x residual SD 0.118). Flagged as extrapolation if MAD is outside 0.020-0.049.
- **Pre-written reading of a FAIL:** 34/8-4 S lacks the top hole (photos start at 1170 m; old wells above 950 m scored 0.53, and old wells cut to their deepest 860 m of Tertiary pass 6 of 11). A FAIL is reported with this power and the 34/8-3 precedent; it refutes the model only if both rho are <= 0.

## Secondary endpoints (Holm across the four; same Fisher rule each)
- S1, M2 pixel count, Si/Al.
- S2, Fe/Al and S3, Ca/Al: v8 part A recipe (script 63 `part_a`), frozen M1-type models fitted on the 11 wells.
- S4, pre-Tertiary M1: fitted on the old pre-Tertiary P set (v7: 2,928 bags in 10 wells), own normalisation; scored on the new wells' pre-Tertiary bags (shoe-masked).

## Baselines and descriptive (no rules)
M3, M4, relative depth (after high-pass, sign from the old wells), unfiltered rho (trend left in), depth-only unfiltered rho (sign from the old wells); T1-P partial (Ba, Ca/Al, Cl) and the correlation of the prediction with high-passed Ba; lag profile -5..+5 bags with the autocorrelation-only curve; top-fifth hit rate (as e_user_numbers.py).
Dropped before freezing (not coded, so not run): the sand/clay AUC with re-fitted E2 and D1 classifiers, and the pre-Tertiary TVD sensitivity. Neither can be added after the blind run except as a separately labelled exploratory analysis.

## Sand audit (frozen rule, first_break/analysis/SAND_AUDIT_RULE.md)
- GR label zones were set blind (label_zones.json, LABEL_ZONES_NOTES.md): 34/8-4 S two Tertiary zones, 1155-1815 and 1863-2027 m (Balder excluded), sand anchor 1522-1550 m (52 API), shale anchor 1320-1435 m (69 API; small 17 API contrast stated as a risk). 34/8-1 has no clean open-hole Tertiary sand, so no Tertiary zone; its Jurassic zones are for the descriptive AUC only.
- The sands found by the rule and their bag counts were computed from GR and bag depths only (`v11/audit_candidates.csv`, 2 December): 34/8-1 none (no Tertiary zone); 34/8-4 S two sands, 1488-1510 m (0 inside bags, 11 flank) and 1519-1552 m (2 inside, 10 flank). **Neither is testable under the frozen rule (>= 3 inside bags), so the audit has no testable sand in v11**; the script reports this and nothing else. Bag counts (bag_counts.json): Tertiary scaling set 177 and 116, pre-Tertiary 482 and 667; all listed shoes found.
- Descriptive: pairs won by the sand bag (Si/Al) and by M1 for each testable sand.

## Seeds and environment
PCA random_state 0; circular shifts deterministic; `pip freeze` of the repository venv hashed. No other random step.

## What would change the paper
PASS: "In two wells never used in any round, the frozen model again tracked local Si/Al." FAIL: reported in the same place, with equal weight, read as above.

## Not in v11
No photographs or XRF for 34/8-2, -5, -7, -8, -9 S, -10 S, -11 (information and report PDFs only). Not tested: W_2, U_1, the fine-tuned ResNet-18.

## Ask Diskos / NOROG DCP
1. W_1 photographs and XRF (LAS, RAW CSV, ANALYSIS CSV) for the seven wells, or confirmation that they were never sampled. 2. CR2 raw files for 34/8-1 and 34/8-4 S. 3. XRF reference-standard runs for both wells. 4. Capture dates and session logs.
