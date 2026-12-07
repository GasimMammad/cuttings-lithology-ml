# v12 results: frozen photograph predictions against new labels in 34/8-1 and 34/8-4 S

Single blind run on 6 December 2026, 23:29 GMT. The freeze was at 23:28 (`V12_PLAN_HASH.txt`). The run ended with no block errors.
Source of every number: `results/blind_results.json`, which `score_v12.py --blind` writes. Audit: `review/R3_results.md`.

Dating note (R3):
- Plan and log notes that say "7 December", and the reading-log clock times "23:40 UTC" and "~00:00", are wrong.
- File timestamps show that everything happened on 6 December:
  - the readers resumed at about 23:14;
  - the labels step ran at 23:28:10;
  - the plan was final at 23:28:40;
  - the freeze was at 23:28:42;
  - `blind_started.json` was written at 23:28:51.53, and `blind_results.json` 0.14 s later.
- The order of events is unchanged.
- The second core reading was done by Sonnet 5.5 (medium effort) on 6 December.

R3 audit (`review/R3_results.md`): **the results stand, with caveats**. All 26 file hashes and the pip-freeze hash match, and R3's own code, sharing nothing with `score_v12.py`, recomputed P1, S2, S1 and the eligibility counts from the frozen inputs and reproduced them exactly. R3 did not rerun `score_v12.py` or audit the upstream steps (tiling, reading, the v11 predictions). One R3 sentence is withdrawn: "the true tail probability is smaller" (R3 §2) is not established by 200 shifts.

**What kind of test this is (wording, 7 Dec 2026).** Not "pre-registered". The predictions were frozen on 2 December, before any mud-log tile was read. The labels were then transcribed and checked (G1, G2, eligibility), and the scoring plan and code were frozen and hashed after those checks but before any label was joined to a prediction. Call it a *frozen, label-blinded test*. The new wells' photographs (not their chemistry or labels) set each well's own feature scale: Tertiary bags for M1, pre-Tertiary bags for S4 (`score_v11.py` lines 239–241). That is inference-time normalisation on unlabelled data, not leakage, but it means the method needs the finished well.

## Endpoints

| Endpoint | 34/8-1 | 34/8-4 S | Combined | Verdict |
|---|---|---|---|---|
| **P1** S4_preT vs wellsite sand fraction, below base Cretaceous (primary) | ρ 0.44, 221 bags, p 0.005 | ρ 0.40, 271 bags, p 0.005 | Fisher p 2.9e-4 | **PASS, replicated in each well** |
| **S2** M1 vs sand fraction, Tertiary | ρ 0.24, 173 bags, p 0.005 | ρ 0.25, 114 bags, p 0.010 | Fisher p 5.4e-4; Holm 0.001 | **PASS** (Holm, m = 2) |
| **S1** S4_preT AUC, cored sandstone vs mudstone | no core truth | AUC 0.70 (68 sandstone, 30 mudstone), circular p 0.015 | – | **DESCRIPTIVE** (second core reading agreed 0.64 < 0.90) |

Notes on the table:
- p is the circular-shift p over 200 shifts; its smallest possible value is 1/201 = 0.005. Both P1 wells sit at that floor, so p measures resolution, not strength; the Fisher value is the planned summary computed from two floor values and is not a precise tail estimate. Strength is given by ρ and by its distance from the null (post hoc section below).
- The ρ are high-passed Spearman values. Stretches are split at casing shoes, and stretches under 30 bags are dropped. That is why P1 keeps 271 of 324 bags in 34/8-4 S.

Pre-written reading (P1): "the frozen model followed the wellsite sand fraction in two wells it never saw". The clause "through its tracking of Si/Al" is not added, because the partial ρ is positive in both wells.

## What stands behind P1

| | 34/8-1 | 34/8-4 S |
|---|---|---|
| Measured Si/Al vs sand fraction (G3) | 0.49 | 0.25 |
| Partial ρ of photographs given measured Si/Al | +0.15 | +0.31 |
| No-added-skill value ρ(S4, Si/Al) × ρ(Y, Si/Al) | 0.34 | 0.13 |
| Colour and texture, 15 features (R-E) | 0.36 | 0.19 |
| Relative depth, high-passed (edge-driven) / unfiltered | −0.00 / −0.08 | −0.08 / −0.57 |
| Without carbonate + marl ≥ 30 % or coal | 0.44 | 0.36 |
| Sand + silt as label | 0.44 | 0.40 |
| Reader JB in place of JA on JB's tiles | 0.43 | 0.40 |
| Lag profile, −3…+3 bags | peak at 0 (0.43) | peak at 0 (0.38) |
| Expected from the old six wells (v9 K2b) | median 0.50, range 0.16–0.52 | |

- **The photographs carry sand information that measured Si/Al does not.** In both wells the partial ρ is positive and the observed ρ is above the no-added-skill value. In 34/8-4 S the photographs follow the sand fraction better than the measured chemistry does.
- **The network beats the engineered colour-and-texture model** in both wells.
- **The labels behave like sand.** Y falls where gamma ray rises (descriptive key):
  - 34/8-1 D: ρ −0.31;
  - 34/8-4 S D: ρ −0.36;
  - 34/8-4 S Tertiary: ρ −0.32.
  - 34/8-1 Tertiary has no named GR source.

## S1 and the core extras (descriptive)

**34/8-4 S core labels:**
- AUC 0.70. Leaving out each of the 17 core runs gives 0.68–0.72, so no single run carries it.
- Positive control: measured Si/Al gives AUC 0.78 (≥ 0.60), so the cored-depth bags do carry the cored lithology.
- Relative depth gives AUC 0.50.

**Sensitivities:**
- weight ratio ≥ 0.5: 0.70;
- without the first bag of each run: 0.71;
- labels shifted −1 bag: 0.59;
- labels shifted +1 bag: 0.75.

**Physical checks:**
- The median dry weight is 1.25 × the uncored D bags.
- The median interval is 3 m.
- 5 % of labelled bags straddle a run boundary.

**Why it is not tested:** the second blind reading of core 15 was taken from a different document (the handwritten 1991-02-26 description against the 1991-09-30 graphic log). It agreed at 0.64; on sand against mud only, 34/40 = 0.85. The truth label itself is uncertain at the 0.5 m scale.

**Plugs, bags with a plug inside their interval:**
- 34/8-1 (69 bags): bag Si/Al vs porosity ρ 0.29 and vs log permeability ρ 0.44; S4 gives 0.13 and 0.26.
- 34/8-4 S (130 bags): Si/Al gives 0.31 and 0.29; S4 gives 0.03 and −0.02.

**WP4, 34/8-1 Jurassic gamma-ray sand/clay labels (16 sand / 25 clay; small n, descriptive):** AUC is 1.00 for Si/Al, 1.00 for S4_preT (0.998) and 0.88 for the frozen v2 E2 classifier.

## Process and disclosures

- **Labels.** Mud-log percentages were read blind from 40 m tiles of the sheet in use (ENCL_1 for 34/8-1; the MD plot for 34/8-4 S).
  - JA (Opus 5.5, medium effort) read 119 tiles.
  - JB (Sonnet 5.5, high effort) read 42: a seeded 20 % sample plus one pre-declared Tertiary top-up of 8 + 8 tiles. The Tertiary informative n went from 15 to 49.
- **G1.** Passed. One automatic outlier was checked by eye (`mudlog/G1_ANALYST_CHECK.md`).
- **G2.** Passed on both sets, with and without the informative-Spearman gate. That gate is from v8 and was added to the plan table at R2.
  - Over the 243 shared bag intervals (110 D, 133 Tertiary), JA and JB differed on sand + sandstone in 3, all in 34/8-1 and by at most 10 percentage points; in 34/8-4 S they differed in none of 141. (Corrected 7 Dec 2026: an earlier line here said they "never differed"; that holds only within 34/8-4 S.)
  - They did differ on clay, carbonate, silt, tuff and "other", and on block boundaries. The readings are not copies.
- **Interruptions.**
  - A usage limit stopped four readers part-way; they resumed from the first unread tile.
  - Two JB readers saw one raw tile crop of another reader, through a shared scratch file name. They did not use it, and no reader output was visible to them.
- **Core truth.**
  - 34/8-1 has no bed-level core description on DISKOS: the SED report is formation-scale and covers the Brent cores only.
  - 34/8-4 S core tops all equal the Sodir tops.
- **Prior knowledge.** The predictor (S4_preT) was chosen knowing its v11 ρ against Si/Al in these wells (0.57, 0.53). The positive partial ρ given Si/Al is the answer to that.
- **Reviews.**
  - R1 (plan): approve with 9 changes, all applied.
  - R2 (code): approve with 7 fixes, all applied. It found a hash bug that would have crashed the run before `blind_started.json`; it was fixed and covered by a dry run on synthetic labels, whose output was deleted unread.
  - The replay gate reproduced v11 P1 exactly.
- **Not in v12:** UV and W_2 photographs, refitted models, the seven DISKOS wells without photographs or XRF, and horizon or sinkite interpretation.

## Caveats from R3: limits on what may be claimed
1. **The predictor was chosen after its Si/Al tracking in these bags had been seen.**
   - The positive partial ρ has no null, and Si/Al is measured with error, so the control under-adjusts.
   - In 34/8-1, Si/Al alone (0.49) beats the photographs (0.44), and the no-added-skill value is about 80 % of ρ.
   - 34/8-4 S is the clean case.
   - So claim "partly independent of chemistry", not "independent".
2. **The labels are AI transcriptions with near-perfect agreement on sand** (3 of 243 intervals differ; none of 141 in 34/8-4 S).
   - G2 therefore shows the reading is reproducible, but cannot measure reading error, and the JB swap is almost uninformative.
   - The external support is the gamma-ray key (ρ −0.31 to −0.36). Quote only ρ for it, not its printed p.
3. **S1 is not a test.** `blind_results.json` prints `verdict_holm: FAIL` for S1; write "descriptive (not tested)", and do not present the AUC of 0.70 as a test.
4. **Other points:**
   - ρ on all 324 bags in 34/8-4 S is 0.381 (0.400 on the 271 kept).
   - WP4's AUC of about 1 reflects a few thick gamma-ray-defined zones, not bag-level skill.
   - R2's fixes were not re-reviewed, but R3 checked they are present in the frozen code.
   - The lag profile peaks at 0, so the agreement is matched depth by depth and is not a trend artefact.

## Post hoc (exploratory, 7 Dec 2026; `posthoc/posthoc_v12.py` → `posthoc/posthoc_v12.json`)
Written after the external review of 7 December; no frozen file changed.

| | 34/8-1 | 34/8-4 S |
|---|---|---|
| P1 ρ (kept bags) | 0.436 | 0.400 |
| 200-shift null: mean, SD, max | −0.01, 0.10, 0.36 | −0.02, 0.07, 0.15 |
| Distance from the null | 4.5 SD | 5.7 SD |
| 2000-shift grid: shifts ≥ observed | 0 | 0 |
| 95% moving-block bootstrap (10-bag blocks) | 0.23–0.54 | 0.28–0.55 |
| Partial ρ given Si/Al, kept bags; circular null (S4 shifted, 2000) | 0.147, p 0.042 (z 1.9) | 0.328, p ≤ 0.0005 (z 4.8) |
| Si/Al reliability at which the partial would be zero (classical error) | 0.79 | 0.33 |
| Mean logged sand, top vs bottom fifth of the local (high-passed) score | 65% vs 23% (all 36%) | 68% vs 46% (all 62%) |

Reading:
- **34/8-4 S**: the photographs carry sand information beyond measured Si/Al. To explain it away, two thirds of the high-passed Si/Al variance would have to be noise. In the old wells, instrument noise on the standard is 4–25% of it; sampling noise is unmeasured.
- **34/8-1**: the photograph signal cannot be separated from chemistry. Its partial is marginal, and a Si/Al reliability of 0.79 would erase it, which is plausible.
- So write "beyond chemistry in one well of two", not "partly independent of chemistry" in general.
