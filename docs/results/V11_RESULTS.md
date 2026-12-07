# v11 results: blind test in two new wells (2 December 2026)

Plan: V11_PLAN.md (FINAL, frozen 18:32:07; hashes in PLAN_HASH.txt, sha256 6ebdc639...). Scored once at 18:32:19 by score_v11.py --blind. Reviews: R1 plan, R2 code, R3 verification, R4 results (integrity holds; P1 and S1 recomputed independently from the raw XRF). Status: hash-logged internal pre-registration (no external timestamp).

## Primary (P1): PASS, replicated in each well
Frozen ResNet-50 model (fitted once on 2,021 Tertiary bags of the 11 old wells), within-well high-passed Spearman with measured log10 Si/Al:
| well | bags | rho | circular p | null SD units | rho predicted from spread (band) | trend left in |
|---|---|---|---|---|---|---|
| 34/8-1 | 177 | 0.44 | 0.005 (floor) | 5.7 | 0.42 (0.23-0.61) | 0.86 |
| 34/8-4 S | 116 | 0.41 | 0.005 (floor) | 3.9 | 0.48 (0.29-0.67) | 0.75 |
Fisher p 2.9e-4 (both per-well p at the 1/201 floor: report rho, not p, as strength).

## Secondary (Holm across four): all PASS
| | 34/8-1 | 34/8-4 S | Holm p |
|---|---|---|---|
| S1 pixel count, Si/Al | 0.38 | 0.32 | 0.0011 |
| S2 Fe/Al | 0.31 | 0.22 | 0.0012 |
| S3 Ca/Al | 0.42 | 0.35 | 0.0011 |
| S4 pre-Tertiary Si/Al (482, 667 bags) | 0.57 | 0.53 | 0.0011 |

## Baselines and descriptive
- Mean colour 0.05 and 0.00 (old wells 0.23): fails; the single-colour links reverse in the new wells (R4). 15 colour and texture features 0.23 and 0.29. Relative depth after high-pass 0.04 and -0.18. Depth only, trend left in, 0.67 and 0.18.
- Not mud: partial on Ba, Ca/Al, Cl 0.44 and 0.38; prediction against Ba -0.11 and +0.14.
- Lag profile peaks at the same bag in both wells (34/8-4 S broader: 5 m bags, a 20-40 m pattern).
- Top-fifth hit rate 36% and 46% (chance 20%).
- Robust (R4, descriptive): leave-one-out 0.43-0.46 and 0.39-0.43; trimmed 0.37 and 0.34; shoe exclusions up to 100 m 0.43-0.45 and 0.42-0.44; windows 25-200 m all positive.
- Caution (post hoc): skill sits in different intervals: 34/8-1 0-1500 m (0.61) not 1500-2006 m (0.13); 34/8-4 S strongest in Balder/Sele 1900-2030 m (0.69); without it 0.25 (p 0.015).
- Sand audit: no testable sand (recorded before the run).

## Wording (R4)
May say: in two wells never used in model development, the frozen model tracked high-passed Si/Al (rho 0.44 and 0.41); the pre-registered rule passed and replicated in each well; the pixel count passed (0.38, 0.32); mean colour did not (0.05, 0.00); mud, depth, shoe intervals and influential bags do not explain it; the agreement sits in different intervals in the two wells.
Must not claim: generalisation beyond block 34/8 and the same DCP programme and lab; power or p as strength; blind model selection; in-situ formation chemistry (it is the same bag, cavings included); any sand result; post-hoc colour stories; public pre-registration.
