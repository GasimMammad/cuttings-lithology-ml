# Sand audit: rule (written 1 December 2026, after the pilot e_sand_audit2-4 had been seen; therefore EXPLORATORY)
Open-hole gamma-ray zones and clay/sand anchors of the project's config.py (LABEL_ZONES). Vsh from a 3 m running median of gamma ray.
Sand: Vsh < 0.30 over >= 20 m, gaps <= 2 m closed. Sand bag: stated interval at least 2 m inside the sand. Shale bag: interval-mean Vsh > 0.60, within 80 m above or
below the sand, at least 5 m from any sand >= 3 m thick. A sand is testable with >= 3 bags of each kind. Intervals longer than 12 m are dropped.
Statistic: P(Si/Al of a sand bag > Si/Al of a shale bag), ties 1/2 (AUC). Also the same for the held-out network score (v7 pred_RD) and for the share of bright colourless pixels.
Null: Si/Al circularly shifted along the well (all bags), 2000 shifts, count of sands with AUC > 0.5 (masks unchanged).
Sensitivity: thickness 15/20/30 m, inside tolerance 0/2/5/10 m, flank 50/80/120 m; Vsh cut 0.2/0.4; bag depths shifted -20...+20 m.
