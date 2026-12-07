# v12 reading log
- 6 Dec 2026, from 19:05 UTC: JA (Opus 5.5, medium effort) 6 folders / 119 tiles; JB (Sonnet 5.5, high effort) 4 folders / 26 seeded tiles (seed 20261206).
- ~20:00: usage limit stopped JA 34_8-1_D (11/23), JA 34_8-4_S_D_a (15/16), JA 34_8-4_S_D_b (13/16), JB 34_8-1_D (2/5); resumed 23:14 UTC from the first unread tile, earlier lines untouched.
- Shared scratchpad: two JB readers (34_8-4_S_D, 34_8-1_D) report that a crop file name collided with another reader's crop, so a raw tile crop of another agent appeared once in their viewer; both re-cut and did not use it. No reader output was seen. Resumed readers used private scratch subfolders.
- Unsure blocks reported: JA 34_8-1_T_a 1, T_b 15 (tuff/claystone "v" 1835-1930 m), 34_8-4_S_T 1, 34_8-4_S_D_a 8, 34_8-4_S_D_b 52; JB 34_8-1_T 3, 34_8-4_S_T 0, 34_8-4_S_D 9, 34_8-1_D 11.
- 23:40 UTC, G2 (labels only, JA 34_8-1_D still incomplete): Tertiary informative n = 15 < 30. Top-up rule fixed now, before more reading: JB reads the next tiles in the seeded jb_order, 8 per well per batch (folders JB/<well>_T_topup<k>), and G2 is recomputed after each batch until informative n >= 30 or the T tiles run out.
- Sand agreement check (labels only): over 200 common bag intervals JA and JB never differ on sand (+ssst) but differ on clay 17, carb 12, other 6, silt 4, tuff 3; block boundaries often differ, so the readings are not copies. The one tile with identical blocks and notes has empty notes in both.
- 7 Dec ~00:00 UTC: after top-up batch 1 (8 + 8 seeded tiles), Tertiary G2 informative n = 49 >= 30; pooled gates pass; per-well gates pass (34/8-1 n 66, 34/8-4 S n 67). No further top-up.
- JA 34_8-1_D complete (23/23; 119 unsure blocks, mostly a non-legend 'pi'/double-bar glyph from ~3065 m written as 'other', possibly shale = clay; Y (sand + ssst) is unaffected). JA reading complete: 119 tiles.
- 7 Dec: second core reading 0.64 (< 0.90) -> S1 descriptive (R1-5). Recorded in V12_PLAN.md before the freeze.
