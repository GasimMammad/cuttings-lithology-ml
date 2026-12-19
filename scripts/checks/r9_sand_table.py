"""Supplementary Table S2: the 14 testable sands with the end-members used (review item 2). Read only; writes r9_sand_table.csv."""
import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sand_audit.py")).read().split("T = run();")[0]
__file__ = os.path.abspath(__file__); exec(src)
T = run()
rows = []
for r in T.itertuples():
    D, V, Z, b = cache[r.well]
    zi = int(Z[np.argmin(np.abs(D - r.top))]); z = C.LABEL_ZONES[r.well][zi]
    gr = L3.load_gr(P / C.GR_SOURCES[r.well][0]); cl, sh, info = L3.anchored_endmembers(gr, z)
    rows.append(dict(well=r.well.replace("_", "/").replace("/A", " A"), zone=z["name"], run_m=f"{z['range'][0]:.0f}-{z['range'][1]:.0f}",
                     clean_API=round(cl, 1), clean_anchor=f"{info['sand']['top']:.0f}-{info['sand']['base']:.0f} {info['sand']['name']}",
                     shale_API=round(sh, 1), shale_anchor=f"{info['shale']['top']:.0f}-{info['shale']['base']:.0f} {info['shale']['name']}",
                     top_m=round(r.top, 1), base_m=round(r.base, 1), thick_m=round(r.base - r.top, 1), n_sand_bags=r.n_in, n_shale_bags=r.n_fl,
                     SiAl_sand=round(r.sial_in, 2), SiAl_shale=round(r.sial_fl, 2), pairs_won=round(r.auc, 2), pass_=bool(r.auc > .5),
                     logged_sand_pct=None if not np.isfinite(r.logged_sand) else int(np.floor(r.logged_sand + 0.5))))  # half up, as Figure 3b
S = pd.DataFrame(rows); S.to_csv(os.path.join(HERE, "r9_sand_table.csv"), index=False); pd.set_option("display.width", 300); print(S.to_string())
