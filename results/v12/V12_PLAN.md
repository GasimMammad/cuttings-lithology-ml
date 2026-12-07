# v12 plan: new labels in the two new wells (mud logs, cores), tested against frozen predictions

Status: DRAFT 2 (6 December 2026; G1 result, read range and the 1164 m shoe added the same day, before any reading). R1 (plan review, Opus) returned APPROVE WITH CHANGES; all nine required changes are applied, with R1's wording (`review/R1_plan.md`). Of the optional items, WP1 and WP5 are dropped, the GR source is named, and "dry weight" replaces "washed weight". S2 stays a secondary endpoint, so Holm uses m = 2.

R2 (code review, Opus, 7 December) returned APPROVE WITH CHANGES. All 7 required fixes are applied, plus optional items 1–5 and 9–12 (`review/R2_code.md`).

Run order before the freeze:
1. `core_second_check.py`: 0.64, so S1 is descriptive.
2. `--labels`: G2 passes on D and the Tertiary; all four well-sets are eligible.
3. `--dryrun`: synthetic labels, no block errors; output deleted unread.

Then the freeze. After the freeze, these are hashed into `V12_PLAN_HASH.txt` with SHA-256, and nothing below may then change:
- this file;
- `score_v12.py`;
- the label files;
- the core tables;
- the frozen predictions;
- the Python environment.

## Why
v11 (2 December 2026) passed. In 34/8-1 and 34/8-4 S, which had never been used, the frozen photograph model followed local Si/Al (ρ 0.44 and 0.41). v11 tested chemistry only.

v12 asks the geological question in the same two wells, using labels nobody has yet read:
1. Do the frozen photograph predictions follow the **wellsite geologist's sand fraction** below base Cretaceous? The old wells gave a median of +0.50 there (v8 D, six wells; v9 K2b).
2. Do they separate **cored sandstone from cored mudstone** in bags taken at cored depths?

Both questions use frozen predictions made on 2 December, before any v12 label existed.

## What is already known (disclosure)
- **Results already seen.**
  - The analyst has seen the v11 results (photographs against XRF in both wells).
  - This includes the v11 S4 per-well ρ against Si/Al over the whole pre-Tertiary: **0.57 in 34/8-1 (482 bags) and 0.53 in 34/8-4 S (667 bags)**.
  - The P1 predictor was chosen knowing these values.
- **Labels not yet read.** No one working on the cuttings has read a mud-log percentage or a core-lithology value.
- **Logs used before.** The new wells' wireline logs were used in the seismic well tie of the sinkite study.
- **Label-free facts used to write this plan**, from bag depths, casing and Sodir core tables only:

  | | 34/8-1 | 34/8-4 S |
  |---|---|---|
  | Bags | 666 | 789 |
  | Depth range | 440–3610 m | 1170–4150 m MD |
  | Tertiary bags | 181 (177 with Si and Al > 0) | 116 |
  | Base Cretaceous | 2764 m | 2902 m MD |
  | Bags below base Cretaceous | 304 | 460 |
  | **D set** (shoes, liner and cores masked) | **231** (2833–3608 m) | **327** (2902–4150 m) |
  | **Bags inside the Sodir core intervals** | **72** (13 cores, 2768–3520.6 m) | **130** (17 cores, 3005–4071.5 m) |

  Bag spacing below base Cretaceous is 3 m in both wells.
- **Counts under the R1 rules.** These are computed by `score_v12.py` from geometry only, before any reading was joined. Three rules change them: any overlap of (a, D] with a core removes the bag; the 1164 m shoe is masked; and a bag needs a previous-bag interval of ≤ 12 m.

  | | Pre-label D set | Pre-label Tertiary set | Bags overlapping a core | Irregular-grid bags |
  |---|---|---|---|---|
  | 34/8-1 | 226 (2835–3608 m) | 177 | 74 | 1 |
  | 34/8-4 S | 324 (2902–4150 m) | 114 | 132 | 0 |

  These replace the draft-1 figures above.
- **Replay gate (R1-1): PASS.** With `groups=None`, `circ_null_g` reproduces v11 P1 exactly: 0.4402 and 0.4092, p 0.005 (`results/replay_gate.json`).
- **GR labels** (`v12/labels`): 34/8-1 Jurassic has 16 sand and 25 clay; 34/8-4 S Tertiary has 4 sand and 9 clay.
  - Sources: in 34/8-1, raw run ISF-LSS-GR-5 (2733–3618 m, open hole); in 34/8-4 S, the DIL-LSS-GR composite, which equals run 1_2 (`v11/LABEL_ZONES_NOTES.md`).
  - So a gamma-ray AUC is descriptive in 34/8-1 and is not computed in 34/8-4 S.

## Blinding and order of work
1. **Labels made blind.**
   - An agent tiles and depth-calibrates the mud-log sheets (`mudlog/`). It does not read percentages.
   - Two readers transcribe the cuttings-lithology percentages from the tiles.
     - Reader JA (Opus) reads all tiles.
     - Reader JB (Sonnet) re-reads a seeded sample (G2 below, seed 20261206).
     - Both follow the v7 written rules (`v7/step3/reader_rules*.md`, `reader_rules_jt_addendum.md`).
     - Readers see tiles only: no photograph, XRF, prediction or result.
   - An agent blind to photographs, XRF and predictions builds the core tables (`core/`) from the core reports. The log records which agent did the core OCR, with model and date.
2. **Gates on labels only** (below). Eligibility and counts use labels and depths only.
3. **R2 code review, then freeze** by hash.
   - `score_v12.py --blind` writes `results/blind_started.json` before it reads any label–prediction pair. The file holds the hashes of the labels and predictions.
   - It saves after each block and refuses to start if a results file exists.
   - It is run **once**. Any later fix is a separate, labelled run.
4. **R3 audit** of the results by a fresh reviewer.

## Frozen inputs (no refitting in v12)
- **Predictions:** `v11/results/blind_predictions.csv` (hash in v11 `PLAN_HASH.txt`).
  - **S4_preT:** the pre-Tertiary network model. It was fitted on the old P set (2,928 bags, 10 wells), and the new wells are normalised over their own pre-Tertiary bags.
  - **M1:** the Tertiary network model.
- **Baselines**, computed before any label join and hashed in `blind_started.json`:
  - **R-E pre-Tertiary:** 15 features, using the recipe of `63.pre_tertiary` pPre. Fitted on the old P set and applied to the new wells with their own normalisation.
  - **Relative depth:** sign taken from the old wells, as in v8.
  - **Measured Si/Al:** a reference, not a predictor.

## Label construction (as v7/v8, unchanged)
- **Y** = cuttings sand fraction, length-weighted over the bag interval (previous bag depth, bag depth]. Class `ssst` counts as sand. Y is kept only if the reading covers ≥ 0.80 of the interval (MIN_COVER).
- Classes, block handling and the format fix follow `57_v7_mudlog_labels.py` and `67_v8_jt_score.py`.
- A bag is dropped if it lies in a 10 m grid cell whose pixel height differs from the sheet median by > 5 % (`irregular_grid`).
- **Tiles read.** Only tiles covering the endpoint sets are read:
  - 34/8-1 ENCL_1: 400–2040 m (Tertiary) and 2720–3640 m (D).
  - 34/8-4 S: 1120–2040 m (Tertiary) and 2880–4160 m (D).
  - That is 119 tiles of 40 m (`readers/manifest.csv`). The Upper Cretaceous between them is not in any endpoint and is not read.
- **Enclosure overlap** (R1-3). This is committed in a label-free table before any reading.
  - The table lists each enclosure's depth range and scale, and whether it has a cuttings-% column.
  - For each metre, the cuttings column at the larger scale is used. At equal scale, the lowest e-number is used.
  - Tiles of unused enclosures are not read.
  - The script asserts that no blocks overlap.
  - `irregular_grid` uses the enclosure in use.

## Gates (labels only; a failed gate stops that work package)
- **G1, depth:**
  - Every printed depth label in the read range lies within ±1 m of its calibrated line.
  - No bag is used more than 100 m from a checked label.
  - **Measure.** The deviation is the automatic label-centre offset (`mudlog/calib/*_G1_check.csv`) minus the sheet's median offset, which is a constant label-placement convention. Labels the script drops, and any deviation over 1 m, are checked by eye against the printed grid line.
  - **Result (6 December, before reading; `mudlog/G1_ANALYST_CHECK.md`): PASS.**
    - 34/8-1 ENCL_1: checked labels every 100 m from 400 to 3600 m. One automatic outlier (3300 m, −1.11 m) is a truncated label; by eye, the line lies on the grid line.
    - 34/8-4 S: labels every 50–100 m from 400 to 4100 m, within 0.13 m.
- **G2, reader agreement:**
  - **Sample.** G2 is computed separately for D and for the Tertiary. JB reads a seeded 20 % per well and set (at least 2 tiles), topped up to ≥ 30 informative intervals. An interval is informative if either reader gives ≥ 10 % sand.
  - **Pooled thresholds (v8).** These hold on each set:

    | Measure | Threshold |
    |---|---|
    | Spearman | ≥ 0.80 |
    | Share of \|JA − JB\| > 20 points | ≤ 0.15 |
    | \|Mean signed difference\| | ≤ 5 points |
    | Informative n | ≥ 30 |
    | MAD on the informative subset (mean absolute difference) | ≤ 10 points |
    | Spearman on the informative subset (v8 gate; added to this table at R2 on 7 December, after a first `v12_G2.json` existed) | ≥ 0.60 |

    The pooled result is reported both with and without the last gate. The result of record includes it, as in v8.

  - **Presence.** Where JA ≥ 20 %, JB ≥ 10 % in ≥ 80 % of intervals, and the same with the readers reversed.
  - **Per well.** Spearman ≥ 0.60; otherwise MAD ≤ 10 points.
  - **On failure, the v8 rule applies.** There is no re-read. A well that fails leaves. A failed pooled gate drops the worst well once. There is no clarification round, because re-reading only the discordant tiles inflates agreement.
- **Eligibility per well and set** (the v8 amended rule, fixed before any join):
  - ≥ 30 labelled bags (MIN_BAGS);
  - ≥ 15 informative bags (|high-passed Y| ≥ 0.05);
  - informative bags in ≥ 3 distinct 30 m bins on a grid from 0 m MD, spanning ≥ 90 m.

  A well with fewer than 30 rows kept by `circ_null` is ineligible.
- **WP3 eligibility:** see S1.

## WP2 primary endpoint P1: photographs against the wellsite sand fraction below base Cretaceous
- **Set D** (as v8 D). A bag is in D if it meets all of these:
  - at or below base Cretaceous (34/8-1 2764 m; 34/8-4 S 2902 m MD);
  - Si and Al > 0;
  - not within 0–15 m below a casing shoe;
  - no part of its interval (a, D] overlaps a Sodir core interval;
  - a valid Y, and not irregular-grid.
- **Shoes.** Types CONDUCTOR, SURF.COND., INTERM. and LINER:
  - 34/8-1: 437, 903, 1754, 2379 and 3610 m (liner).
  - 34/8-4 S: 417, 1146, 2161 and 3662 m. The mud-log header puts the 18 5/8" casing at 1164 m (24" hole to 1164 m), against 1146 m in Sodir. The 0–15 m mask is applied below both depths. The stretch grouping is unchanged, because both lie above the first bag at 1170 m.
- **Names are mapped explicitly** {34_8-1: "34/8-1", 34_8-4_S: "34/8-4 S"}. `63.sodir` must not be used, because it maps 34_8-4_S to "34/8-4/S", which matches nothing. The script asserts 13 and 17 core rows and the shoe depths above.
- **Statistic** (R1-1). For each eligible well:
  - hp_p = `highpass(d, S4_preT, 50, 30, groups=n_shoes_above)`, and hp_y likewise. Both use that well's D bags only.
  - The ρ of record is `rho_kept` of `circ_null(hp_p, hp_y, d, groups=n_shoes_above)`:
    - stretches split at gaps > 30 m and at shoes;
    - stretches < 30 bags dropped;
    - 200 fractions 0.02–0.98, shift clipped to [10, L−10];
    - p = (1 + #null ≥ obs)/201.
  - `67.per_well` ρ is reported beside it.
  - **Replay gate:** with `groups=None`, the new `circ_null` must reproduce v11 P1 to 3 decimals (0.440 and 0.409).
- **Pass rule:**
  - **Two eligible wells:** Fisher combination of the two circular p ≤ 0.05, AND ρ > 0 in both. "Replicated in each well" is also reported if both p ≤ 0.05.
  - **One eligible well:** its p ≤ 0.05 and ρ > 0, labelled "one-well test".
  - **None eligible:** no test; descriptive only.
- **Power** (computed before the freeze; `prep/power_old_D.py`, `prep/power_old_D.json`):
  - **Null SD.** The shoe-split circular null on the six old D wells (v8 JT labels) has a null SD of 0.07–0.18 (median 0.11), scaling as about 1.2/√n.
  - **Normal approximation, one well.** Power is 0.81 at ρ 0.20 and 0.99 at ρ 0.30 with 231 labelled bags. With 100 bags it is 0.51 and 0.81.
  - **Fisher pass with both ρ > 0:**

    | Labelled bags per well | ρ 0.20 | ρ 0.30 |
    |---|---|---|
    | 231 / 327 | 0.98 | 1.00 |
    | 100 / 150 | 0.79 | 0.98 |

  - **"Replicated in each well":**

    | Labelled bags per well | ρ 0.20 | ρ 0.30 |
    |---|---|---|
    | 231 / 327 | 0.75 | 0.98 |
    | 100 / 150 | 0.33 | 0.75 |

  - So a Fisher pass without replication is a likely outcome at ρ ≈ 0.2 if MIN_COVER removes many bags.
  - Effective bags (R2, geometry only). Core masking splits the 34/8-4 S D set into 8 stretches, so `circ_null` keeps at most 271 of its 324 bags. In 34/8-1 it keeps 224 of 226. Power is therefore nearer the 231/271 row than the 231/327 row.
  - **Expected in advance (not a pass rule):** the old six wells gave a median of 0.50 (range 0.16–0.52; v9 K2b, twins out).
- **No-added-skill value** (reported, no rule): ρ(S4, Si/Al) × ρ(Y, Si/Al) on the D set of each well.
- **Pre-written reading:**
  - **PASS:** "the frozen model followed the wellsite sand fraction in two wells it never saw".
    - If, in both wells, the partial ρ of S4_preT given measured Si/Al is ≤ 0, the sentence adds "through its tracking of Si/Al".
  - **FAIL while measured Si/Al follows Y** (G3 ρ ≥ 0.15 in that well): "chemistry agrees with the wellsite log but the photograph model did not transfer".
  - **FAIL with G3 < 0.15:** "label too noisy at bag scale in this well". It refutes transfer only if ρ ≤ 0 while G3 ≥ 0.30.

## Secondary endpoints
- **Multiplicity.** Holm is always used with m = 2 across S1 and S2.
  - An endpoint that was not run counts as p = 1.
  - The p of an endpoint is its Fisher p, or the single-well p when only one well is eligible.
  - A pass needs Holm rejection AND the right sign in every tested well.

### S1, cores (WP3)
- **Truth** (R1-5). The only source is the core description: the 34/8-1 SED_REPORT (`34_8-1_SED_REPORT_1.PDF`) and the 34/8-4 S CORE_DESC (`34_8-4_S_CORE_DESC_*`). Plug remarks, petrography and sidewall cores are never used.
  - **Sandstone:** the principal lithology is sand or sandstone, including silty, argillaceous and calcareous sandstone.
  - **Mudstone:** claystone, shale or mudstone.
  - Everything else is excluded.
- **Unrecovered core** is unlabelled.
- **34/8-1 has no usable core truth** (recorded 7 December, from the source documents only, before any join).
  - Its SED_REPORT describes the cores only as formation-scale units. Its bed-level graphic core log (Encl. 1) is not on DISKOS.
  - So no 34/8-1 core can pass the 0.5 m top check, and none is used.
  - In 34/8-4 S, all 17 described tops equal the Sodir tops.
  - S1 is therefore at most a one-well test in 34/8-4 S.
  - The second blind reading is scored only in wells with core truth.
- **Second blind reading: FAIL, so S1 is DESCRIPTIVE** (7 December, labels only, before the freeze).
  - 34/8-4 S core 15 (seeded) agrees 0.64 per 0.5 m (53 points; threshold 0.90).
  - The first reading came from the 1991-09-30 graphic core log (CORE_DESC ENCL_1); the second came from the 1991-02-26 handwritten description.
  - 6 of 53 points are sandstone in one reading and mudstone in the other. Among points both readings call sandstone or mudstone, agreement is 34/40 = 0.85.
  - By R1-5, S1 is reported as descriptive and enters Holm as p = 1. S2 is then tested at Holm-adjusted p = min(1, 2p), since the descriptive S1 counts as p = 1.
  - In 34/8-1 the SED report does not describe core 11 (it covers only the Brent cores 1–10). That well has no core truth anyway.
- **Depth check.** Each described core top must lie within 0.5 m of its Sodir top. Driller's depth is used for both cores and bags, so no log shift is applied.
- **Second blind agent.** A second agent rebuilds one core per well. If class agreement per 0.5 m is below 0.90, WP3 is descriptive.
- **Bag label.** A bag is labelled if ≥ 80 % of its interval (a, D] is one class. Unrecovered core and uncored depth count against the 80 %.
- **Eligibility per well:** ≥ 10 bags per class, and ≥ 2 separate core runs of each class.
- **Statistic** (R1-6):
  - AUC of raw S4_preT, sandstone over mudstone.
  - **Null:** S4_preT is shifted circularly along the well's v11 S4 scoring sequence. Stretches split at gaps > 30 m and must hold ≥ 30 bags each. The 200 fractions are the same as in P1, and the labels stay fixed.
  - **Also reported:** the AUC of relative depth and of measured Si/Al, and the AUC with each core run left out in turn. Labels sit in 2–4 core runs, so one contact can carry the AUC.
- **Physical checks** (R1-7):
  - **From the bag table, before the join:**
    - dry weight ÷ the median dry weight of uncored D bags in the same hole section;
    - interval length;
    - whether (a, D] straddles a core-run boundary.
  - **Positive control.** If the AUC of measured Si/Al is < 0.60 in a well, a fail there reads "cored-depth bags do not carry the cored lithology". The reason is that kerf rock flour washes out, so a cored-depth bag is mostly cavings or wellsite core chips.
  - **Sensitivities:**
    - weight ratio ≥ 0.5;
    - without the first bag of each run;
    - labels shifted ±1 bag.
- **Rule** as P1, with AUC > 0.5 in place of ρ > 0, under the Holm rule above.

### S2, Tertiary mud log (v7 step-3 analogue)
- M1 against Y on the Tertiary S set, high-passed. Stretches split at the shoes listed above, and the same `circ_null` is used.
- Eligibility is assessed by the v7 C4 rule (≥ 30 bags, ≥ 15 informative, ≥ 3 clusters) and by the amended rule. Both are reported; the amended rule decides.
- The old wells gave a marginal +0.125 here, so a fail is the expected reading for a sparse-sand Tertiary.

## References and descriptive analyses (no rules; reported whatever they show)
- **G3:** measured Si/Al against Y in each set.
- **Gamma-ray key:** Y against interval-mean wireline GR, as in v9 K3, using the GR sources named above.
  - Expected ≤ −0.20.
  - It is reported, and no well is dropped for it.
- **Baselines on the same sets** (R2 notes):
  - The high-passed relative-depth baseline is ≈ 0 except at stretch edges, so its ρ is edge-driven, as in v11. The unfiltered ρ is reported beside it.
  - The lag profile splits stretches at gaps only, not at shoes.
  - R-E pre-Tertiary;
  - relative depth;
  - the partial ρ of S4_preT given measured Si/Al;
  - the lag profile −3…+3 bags.
- **Sensitivities:**
  - without bags with carbonate + marl ≥ 30 % or any coal;
  - sand + silt as Y;
  - JB's reading in place of JA's on the JB sample.
- **WP3 extras:**
  - plug porosity and permeability (`core_plugs.csv`) against bag Si/Al and S4_preT, as a Spearman over bags with a plug inside their interval;
  - bag Si/Al per core-lithology class.
- **WP4:** gamma-ray AUC in the 34/8-1 Jurassic (16 sand, 25 clay) for measured Si/Al, S4_preT and the frozen v2 E2 classifier. It is descriptive, because n is small.

## Seeds and environment
- The JB sample seed is 20261206.
- PCA random_state is 0 (frozen fits only).
- The circular shifts are deterministic.
- The `pip freeze` of the repository venv is hashed.
- Readers are JA (Opus) and JB (Sonnet), as in v7/v8. Model names and dates are logged.

## What would change the paper
- **A P1 PASS** adds one sentence to the First Break paper: "in the two new wells the frozen model also followed the wellsite sand fraction below base Cretaceous, ρ …". It replaces the caveat that the 0.50 rested on an amended eligibility rule in reused wells.
- **An S1 pass** is the first comparison against core rather than against a logger's estimate.
- **A FAIL** is reported in the same place with equal weight.

## Not in v12
- The seven DISKOS wells without photographs or XRF (34/8-2, -5, -7, -8, -9 S, -10 S, -11).
- A-14 H (no photographs).
- UV and W_2 photographs, and any refitted model.
- Updated 13-well estimates (formerly WP1). They are not blind tests and may follow as a separate, labelled exploratory note.
- Horizon or sinkite interpretation (parked until the Viridien data arrive).
