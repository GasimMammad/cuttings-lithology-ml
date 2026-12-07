# Core truth tables, 34/8-1 and 34/8-4 S (built 2026-12-06)

OCR/transcription: macOS Vision OCR (ocrbox, via helper scripts here) plus the PDFs' embedded OCR text; consensus logic, manual crop reading, depth matching and tables by Claude (Sonnet 5.5), 6 Dec 2026. No photos, XRF, predictions, v11/v12 results used.

## Files
core_intervals.csv, core_plugs.csv, core_lith.csv, core_top_check.csv, depth_shift.csv. Scripts: ex_geco1.py / ex_tbl.py / run_geco2.py (plug OCR consensus), corr_geco1.py (manual corrections), cgdig.py / shift_match.py / run_shift.py / build_shift.py (core-gamma vs wireline GR), build_outputs.py (writes tables). Sodir cores: 13 (34/8-1, 2768-3520.6 m) and 17 (34/8-4 S) asserted in build_outputs.py.

## What exists per well
- 34/8-1: 579 plugs (GECO CORE_CONV 1986-03-31, 31 pp; cores 1-13). Core gamma (GECO 1986-02-28). Lithology: only the Norsk Hydro SED_REPORT (formation-scale text, 6 rows). No bed-by-bed core log: the graphic log (Encl. 1) is not on DISKOS. CORE_CONV ENCL_1-4 not used. Discovery Evaluation Report OCR'd: no core-depth-shift statement found.
- 34/8-4 S: 1151 plugs (GECO CORE_CONV 1991-06-30), cores 1-17 (core 17, Lomvi, 4044-4071.5 m). Lithology: read graphically from the Norsk Hydro core log ENCL_1 (CORE_DESC_1991-09-30; 53 intervals). The report states core-log depths are drillers' depth and the GR on the log is loggers' depth. Handwritten CORE_DESC_1991-02-26 not transcribed (OCR unusable); core_lith therefore rests on ENCL_1 only.
- Units: m, mD, %, g/cm3. Depths are MD RKB (34/8-4 S is deviated; no TVD given; all MD). Plug depths are driller/core depth; depth_log_m = core + shift.
- Permeability columns: kh_md/kv_md = Klinkenberg-corrected (Kel). "<0.02" and nmp/npp codes are not numeric: blank in the number columns, printed code in not_measured_codes. porosity = He porosity (blank if not measured). 34/8-1 includes also sum porosity in the work files only.

## Depth shift
Own match: surface core-gamma curve of each core (GECO CORE GRAPH pages) digitised, depth axis from gridline/label (axis checked against core-end spikes, +-0.1 m), compared with wireline GR (34/8-1 LDT-CNL-NGT GR, cross-check ISF GR; 34/8-4 S hybrid GR) over a +-8 m search, 0.6 m smoothing; Pearson r reported in depth_shift.csv with runner-up. Confidence: high r>=0.85 and margin>=0.15; medium r>=0.70, margin>=0.05; low otherwise. Low-confidence cores use a FALLBACK (median of nearest determined cores) and are marked low. 34/8-1: cores 6, 8, 9, 10, 11 low (fallback); core 3 (5.0 m, short core, r 0.80) medium and an outlier against neighbours; 34/8-4 S: cores 14-17 low (curve digitising failed/weak; core 17 is 700 m deeper than the rest, so 1.1 m is a guess). Shifts vary core to core (0.1 to 5.0 m).

## Core-top check (core_top_check.csv)
34/8-4 S: described tops (printed depth labels on the ENCL_1 log) equal the Sodir tops for all 17 cores (diff 0.0, none above 0.5 m). Note: described bases differ from Sodir (e.g. core 16 base 3483.46 vs 3485.5; core 8 3270.4 vs 3272.4: recovery). 34/8-1: check NOT possible, no described core tops available; diff left blank.

## Lithology caveats
core_lith.csv: 34/8-4 S boundaries are read by eye from a 1:200 graphic log (+-0.3-0.5 m); lith_raw uses the log's own annotations/legend names, not verbatim text for every interval; class: sandstone / mudstone (clay/mudstone incl. caliche or rhizocretion mudstone) / other (conglomerate, carbonate beds, heterolithic). Unrecovered intervals ("X" in the log) are simply not listed. 34/8-1 rows are formation-scale units from SED_REPORT pp. 8, 9, 11, 12, partly outside cored intervals (core_no blank); not bed-level truth.

## OCR uncertainty
- Plugs: three sources (embedded OCR, Vision full page at two resolutions, Vision column crops) voted per cell; every row with disagreement, sanity failure (depth order, kel/ka, porosity, grain density) or single-source cell was checked against a crop image: 34/8-1 84 rows, 34/8-4 S about 100 rows. Corrections in corr_geco1.py and in build_outputs.py (C2). Unflagged rows are not individually verified (spot error rate in flagged-and-checked rows ~4%, unflagged rate unknown but expected well below that).
- As printed anomalies in 34/8-1: plug 353 (kel_v 813 > ka_v 530), 418 (kel_h 284 > ka_h 196), 562 (kel_v 0.001 vs ka_v 0.013); also uncertain digit: plug 44 ka_h 162, 69 sum-porosity 28.6. Plug 75 and 155 have no He porosity (only sum porosity); plug 106 all nmp.
- Descriptions (lithology_note) are OCR text of the printed remarks (e.g. "AA" = as above) and still contain OCR typos; do not use them as labels.
- 34/8-4 S: plugs for cores 5/6 carry sample ids such as 1A/1B; ids repeat across cores, key on (core_no, sample_id).
- 1.5-inch plug and seal-peel lists in the reports were not tabulated.
