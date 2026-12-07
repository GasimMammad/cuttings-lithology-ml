# New well data inventory (DISKOS_Data), 2 Dec 2026

Sources read-only: /Volumes/T9/DISKOS_Data/{161537853, 197058980, 536649279}. Blind wells 34_8-1 and 34_8-4_S: only names, sizes, LAS headers, depth lists, photo pixel size were read. No XRF values, no photo content, no GR values.

## 1. Per well

Folder key: A=161537853 (main delivery, all 10 wells), B=197058980 (34_8-4_S photos only), C=536649279 (photos for 34_8-1; photo INF only for 10_S, 11).

| Well | Photos (W_1/W_2/U_1) | XRF LAS / RAW CSV | ANALYSIS CSV | Mud log | Wireline LAS (composited) | Path |
|---|---|---|---|---|---|---|
| 34_8-1 (BLIND) | C: 666/666/666, 440.0-3610.0 m | A: LAS 666 depths 440-3610, 44 curves; RAW CSV 666 depths x 4 ranges | A: 666 rows | A: REPORT_1.PDF + 6 ENCL TIF | ISF-LSS-MSFL-GR 345-3618 (CALI, DT, DTL, GR, SP); DLL-MSFL-GR 2720-2925; LDT-CNL-NGT 891-3622 (CALI, CGR, GR, RHOB); NGT 2358-3431 (SGR); DLWD 2117-3588 (GR); HYB composite 345-3622 (HGR, HDT, HRHOB, HCALI, ...) | 6821DEV ASC/TXT |
| 34_8-2 | none (INF only) | none (INF only) | PDF only | MUD_LOG_REPORT PDF | DIL-LSS-GR 1153-3234 (DT, DTL, GR, SP); LDT-CNL-NGT 1153-3237 (CALI, CGR, GR, RHOB); MWD GR 458-3235 | 6822DEV |
| 34_8-4_S (BLIND) | B: 789/789/789, 1170.0-4150.0 m | A: LAS 789 depths 1170-4150, 44 curves; RAW CSV 789 depths x 4 ranges | A: 789 rows | A: MD_PLOT TIF | DIL-LSS-GR 288-3930 (CALI, DTLF, DTLN, GR, SP); DLL-MSFL-NGT 2148-3672 (SGR, SP); LDT-CNL-NGT 1134-3932 (CALI, CGR, RHOB, SGR); MWD-RES-GR 343-4120 (GRC); HYB 288-4120 | 12104DEV |
| 34_8-5 | none | none | PDF only | MUD_LOG PDF (1991) | DITD-SLT-SGT 1170-3544 (CALI, DT, DTL, GR, SP); LDT-CNT-NGT 1170-3544 (CALI, CGR, GR, RHOB); MWD GR 319-3540; LWD 408-843 | 12495DEV |
| 34_8-7 | none | none | PDF only | none | DITD-SDT-NGT-AMS 1398-5479 (CALI, CGR, DT, SGR, SP); LDT-CNT-NGT-AMS 3213-5479 (CALI, CGR, RHOB, SGR); MWD GRC 368-4768 | 15873DEV |
| 34_8-8 | none | none | PDF only | none | DITE-SDT-SGT-AMS 353-3641 (CALI, GR, SP, DTLF/N); LDT-CNT-NGT-AMS 2550-3641 (CALI, CGR, GR, RHOB); MWD GRC 358-3622 | 16241DEV |
| 34_8-9_S | none | none | PDF only | none | DIFL-AC-GR 284-2472 (AC, CAL, GR, SP); AC-GR 2418-3533; ZDL-CNL-GR 376-3531 (CAL, GR, ZDEN); MWD GRAX 339-3519; step 0.125 m | 17390DEV, TVD ASC |
| 34_8-10_S | none (INF only in C) | none (INF only) | PDF only | MUD_LOG 1993 PDF | SINAS COMP-WIRELINE 378-3489 (CALI, GR, RHOB, DTLF/N, SGR, SP...); COMP-MWD 350-3473 (GRAM, GRAX); CPI-INPUT; LIS/LTI raw | L0768TVD ASC + WELLPATH LAS |
| 34_8-11 | none (INF only in C) | none (INF only) | PDF only | none | SINAS COMP-WIRELINE 1/2/3 344-3166 (CALI, GR, RHOB, DT0P, SP, CGR...); COMP-MWD 355-3146; CPI | L0780TVD ASC + WELLPATH LAS |
| 34_8-A-14_H | none | none | none | MUD_LOG REPORT, MD/TVD plots PDF, INF | no wireline LAS; only MWD formation-pressure LAS (RUN6/7) + MWD_REPORT PDF | WELLPATH_COMPUTED + ORIGINAL_SURVEY ASC |

Other notes. No DLIS files anywhere (LIS/LTI only, for 1, 2, 5, 8, 9_S, 10_S, 11). No casing files and no formation-tops files in any new delivery (the old layout has Formation_tops.txt). Every LAS: step 0.1524 m (0.125 m for 9_S), NULL -999.25, units m. Wireline start-stop above are LAS header values, not GR content checks. Other deliveries per well also hold core, biostrat, test, seismic and PDF reports (not listed).

## 2. Photo vs XRF depth match, W_2

Blind wells, depth sets only:

| Well | photo W_1 | XRF LAS | RAW CSV | ANALYSIS CSV | exact matches |
|---|---|---|---|---|---|
| 34_8-1 | 666 | 666 | 666 | 666 | 666/666 (photo = LAS = RAW = ANALYSIS) |
| 34_8-4_S | 789 | 789 | 789 | 789 | 789/789 |

W_1, W_2 and U_1 share identical depth sets (666 and 789). Depth in file name is metres x 100 (e.g. 123400 = 1234.00 m).

W_1 = standard-processed white-light JPG (fixed white balance via colour-card calibration, meant for quantitative comparison). W_2 = dynamically processed white-light JPG (Adobe Bridge 'Auto', for qualitative interpretation). U_1 = UV JPG (no colour correction). Both W versions derive from the same RAW. So every depth has W_2 (100 percent). The RAW .CR2 files are not delivered in the new set (the old 34_8-3 has them). Source: PHOTO_INF PDF text.

## 3. Differences vs old wells (34_7-6, 34_8-3)

- Pixel size: 6000 x 4000 JPG in all, new and old (INF: 4.3 x 2.8 cm field of view). Same file-name pattern.
- XRF LAS: identical structure. VERS 2.0, NULL -999.25, STEP 0.0 (discrete samples), 44 curves (DEPTH, Balance, 35 trace/major ppm, 7 oxides in wt. %), SRVC NOROG DCP. Old 34_8-3 LAS: 451 rows, 1320-3327 m.
- XRF RAW CSV: same layout. 4 metadata lines, a keV header row (4000 bins), then rows labelled '<depth>m (Main|Low|High|Light Range)', 4 rows per depth. Old 34_8-3 has this CSV too; 34_7-6 does not.
- ANALYSIS CSV columns identical: MD (m), Dry Weight (g), Sample Bag Quality (1,2,3), Sample Box Quality (1,2,3), Sample Recovery (1,2,3), Sample ID, Note. It is sample metadata, no lithology.
- Layout: new = original DISKOS sub-folders (DRILLING/LOGS/WELL_LOG/WELL_PATH/...) and photos split across 3 deliveries; old = flattened per well. New LAS names: HQLD_E/X_2C1__<id>__<well>__<tools>__COMPOSITED__1.LAS, plus HYB composite (mnemonics HGR, HDT, HRHOB, HCALI, HNPHI, HRD...). Old files had short names (34_7-6_DIFL_AC_GR__COMPOSITED.LAS) next to the HQLD ones. 10_S and 11 use 4C-SINAS LAS (DEPT, GR, RHOB, DTLF...). 9_S/10_S/11 logs: DEPT not DEPTH, step 0.125/0.1524 m.
- Mnemonic variation to handle: GR may be GR, GRC, GRAX, GRAM, HGR, SGR/CGR; density RHOB/ZDEN/HRHOB; sonic DT, DTL, DTLF, DTLN, AC, HDT.
- Old 34_7-6 has 243 W_1 and 244 U_1 photos against 659 XRF depths, so photo-XRF is not always one-to-one in old data. In the new blind wells it is.

## 4. Why no photos for 34_8-10_S and 34_8-11, and XRF elsewhere

- Folder C holds only CUTTINGS_PHOTO_INF PDF for 10_S and 11 (and no JPG). The INF PDFs are the generic NOROG DCP boilerplate (word-for-word identical text apart from the well name, checked by diff). They say nothing about data being delivered elsewhere. Same for all _XRF_INF PDFs (2, 5, 7, 8, 9_S, 10_S, 11): text only says 'data are presented in a LAS file for each well', no statement of absence or relocation.
- Searched all three folders: XRF LAS/RAW CSV and ANALYSIS CSV exist only for 34_8-1 and 34_8-4_S (folder A); photos exist only for 34_8-1 (C) and 34_8-4_S (B). Wells 2, 5, 7, 8, 9_S, 10_S, 11 have only INF/report PDFs, no data. Likely the data files for these wells were not delivered (only reports are in the Diskos package), but the files give no explicit reason. Needs a check with Diskos / NOROG DCP if wanted.

## 5. What is usable for what

| Use | Wells / data |
|---|---|
| Blind test (photos + XRF + depth match) | 34_8-1 (666 depths), 34_8-4_S (789): full triplets W_1/W_2/U_1, XRF, ANALYSIS metadata |
| Image-only training augmentation | none new (no other photos) |
| Lithology labels from logs (GR, RHOB, DT, CAL, SP) | all 9 wells with wireline: 1, 2, 4_S, 5, 7, 8, 9_S, 10_S, 11; not A-14_H |
| Depth to TVD / deviation | all except nothing for 10_S/11 DEV text (use TVD ASC / WELLPATH LAS); A-14_H computed path |
| Mud log lithology reference | 1, 2, 4_S, 5, 10_S, A-14_H |
| New training wells with photos or XRF | none |
