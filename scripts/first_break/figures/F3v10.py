"""F3 (v5) fourteen thick wireline sands. (a) Si/Al of every shale bag (grey) and sand bag (black), arrow between the medians, log axis; percentage change of the median.
(b) sand logged by the wellsite geologist, and one real photograph of each kind (bag nearest its group's median Si/Al; frame centre; natural size).
Rule: analysis/SAND_AUDIT_RULE.md; medians, logged sand and photographs from analysis/sand_audit.csv; the single bags are recomputed with the audit's own code and asserted against that file."""
import pandas as pd
from types import SimpleNamespace
from unittest.mock import MagicMock
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from style5 import *

AN = WORK / "first_break/analysis"
T = pd.read_csv(AN / "sand_audit.csv")

# ---------------------------------------------------------------- single bags: run the audit's own functions (nothing is written)
for m in ("skimage", "skimage.color", "sklearn", "sklearn.decomposition", "sklearn.linear_model", "sklearn.pipeline", "sklearn.preprocessing", "34_v3_baselines"):
    sys.modules.setdefault(m, MagicMock())   # imported by the repo's modules, not used by the audit's masks
sys.modules["29_v2_evaluate"] = SimpleNamespace(load_tables=lambda: (pd.read_csv(DATA / "pixel_share.csv"), None))
G = {"__file__": str(AN / "sand_audit.py"), "__name__": "audit"}
exec((AN / "sand_audit.py").read_text().split("\nT = run()")[0], G)
R = G["run"]()
assert len(R) == len(T) == 14 and (R.well == T.well).all()
for k in ("top", "base", "n_in", "n_fl", "sial_in", "sial_fl", "auc", "photo_in", "photo_fl"):
    assert np.allclose(R[k], T[k], rtol=1e-6), k
BAGS = {}
for i, r in T.iterrows():
    D, V, Z, b = G["cache"][r.well]
    s, f = G["masks"](b, G["bodies"](D, V, Z), r.top, r.base, 2, 80)
    up, dn = f & (b.d < r.top).values, f & (b.a > r.base).values
    BAGS[i] = (b.r[s].values, b.r[f].values, b.r[up].values, b.r[dn].values)
    assert len(BAGS[i][0]) == r.n_in and len(BAGS[i][1]) == r.n_fl == up.sum() + dn.sum()
    print(f"{r.well:8s}{r.top:6.0f} {r.base - r.top:3.0f} m  in {r.n_in:2d} {r.sial_in:5.2f}  shale {r.n_fl:2d} {r.sial_fl:4.2f}  AUC {r.auc:.2f}"
          f"  above n{up.sum():2d} {np.median(b.r[up]) if up.any() else np.nan:4.2f} {G['auc'](b.r[s], b.r[up]):.2f}  below n{dn.sum():2d} {np.median(b.r[dn]) if dn.any() else np.nan:4.2f} {G['auc'](b.r[s], b.r[dn]):.2f}")

order = ["24_9-3", "24_9-4", "34_7-4", "34_7-9", "34_7-6"]
T["o"] = T.well.map({w: i for i, w in enumerate(order)})
T = T.sort_values(["o", "top"], kind="stable"); KEY = list(T.index); T = T.reset_index(drop=True)
PCT = [f"{'−' if v < 0 else '+'}{abs(v):.0f}%" for v in (T.sial_in / T.sial_fl - 1) * 100]
LOGGED = ["–" if np.isnan(v) else f"{np.floor(v + 0.5):.0f}%" for v in T.logged_sand]   # halves up
assert (T.auc > .5).sum() == 12 and [p[0] for p in PCT] == ["+"] * 12 + ["−"] * 2 and (T.auc < .5).tolist() == [False] * 12 + [True] * 2
assert LOGGED == ["50%", "0%", "65%", "72%", "81%", "–", "–", "–", "30%", "29%", "1%", "31%", "–", "–"]
assert f"{T.sial_in[0]:.1f}" == "12.8" and f"{T.sial_fl[0]:.1f}" == "3.6" and (T.well[12], round(T.base[12] - T.top[12])) == ("34_7-6", 64)
print(PCT, LOGGED)

# ---------------------------------------------------------------- layout (mm)
WF, H, X0, CW = 170, 84, 20.6, 9.2
SHALEC, GS = "#C9C6BD", REF
fig = figure(WF, H)
xs, x, prev = [], X0, None
for w in T.well:
    if prev is not None:
        x += CW + (0.85 if w == prev else 3.6 if w == "34_7-6" else 2.7)
    xs.append(x); prev = w
XR = xs[-1] + CW
print("right edge", round(XR, 2))
bg = axes(fig, 0, 0, WF, H, zorder=-5); bg.set_xlim(0, WF); bg.set_ylim(0, H); bg.axis("off")
fg = axes(fig, 0, 0, WF, H, zorder=20); fg.set_xlim(0, WF); fg.set_ylim(0, H); fg.axis("off"); fg.patch.set_visible(False)
YP, HP0 = 41.3, 28.0
lab = lambda y, t, va="center", **k: fg.text(X0 - 1.8, y, t, ha="right", va=va, **{"fontsize": 7, "linespacing": 1.08, **k})

letter(fig, 1, H - 0.8, "(a)"); msg(fig, 6.4, H - 3.5, "12 of 14 candidates: Si/Al above shale")
# key
for kx, c, t in ((73.5, GS, "shale bags within 80 m"), (106.8, XRF, "candidate bags")):
    fg.plot([kx, kx + 1.9], [H - 2.6] * 2, color=c, lw=0.7); fg.plot(kx + 3.4, H - 2.6, "s", ms=4.4, mfc=c, mec=c, mew=0.6)
    fg.text(kx + 5.1, H - 2.6, t, fontsize=7, va="center")
fg.plot(135.0, H - 2.6, "s", ms=4.4, mfc="white", mec=XRF, mew=0.9); fg.text(136.8, H - 2.6, "weakest pass", fontsize=7, va="center")
# column heads
for w in order:
    q = T.index[T.well == w]; l, rr = xs[q[0]], xs[q[-1]] + CW
    fg.plot([l, rr], [76.0] * 2, color=BLACK, lw=0.7, solid_capstyle="butt"); fg.text((l + rr) / 2, 76.5, name(w), fontsize=7.8, fontweight="bold", ha="center", va="bottom")
for i, r in T.iterrows():
    fg.text(xs[i] + CW / 2, 73.9, f"{r.base - r.top:.0f} m", fontsize=7.5, fontweight="bold", ha="center", va="center")
    fg.text(xs[i] + CW / 2, 71.1, f"{r.top:.0f}", fontsize=7, ha="center", va="center")
lab(73.9, "thickness", fontweight="bold"); lab(71.1, "top (m)")

# ---------------------------------------------------------------- (a) Si/Al
a = axes(fig, X0 - 1.0, YP, XR - X0 + 1.4, HP0); a.set_yscale("log"); a.set_xlim(X0 - 1.0, XR + 0.4); a.set_ylim(2.35, 34); a.minorticks_off()
a.set_yticks([3, 5, 10, 20]); a.set_yticklabels(["3", "5", "10", "20"]); a.set_xticks([]); a.spines["bottom"].set_visible(False); a.patch.set_visible(False)
a.set_ylabel("Si/Al of the bag", labelpad=2)
for i, r in T.iterrows():
    x0 = xs[i]; hollow = i == 1
    sand, shale, up, dn = BAGS[KEY[i]]
    bg.add_patch(Rectangle((x0, YP), CW / 2, HP0, fc=SHALEC, alpha=0.42, ec="none")); bg.add_patch(Rectangle((x0 + CW / 2, YP), CW / 2, HP0, fc=SANDC, alpha=0.62, ec="none"))
    a.hlines(shale, x0 + 0.35, x0 + 2.05, color=GS, lw=0.6, zorder=2); a.hlines(sand, x0 + CW - 2.05, x0 + CW - 0.35, color=XRF, lw=0.6, zorder=2)
    xa, xb = x0 + 3.0, x0 + CW - 3.0
    a.add_patch(FancyArrowPatch((xa, r.sial_fl), (xb, r.sial_in), arrowstyle="-|>,head_length=2.6,head_width=1.5", shrinkA=1.0, shrinkB=2.3, lw=1.0, color=XRF, zorder=3, mutation_scale=1))
    a.plot(xa, r.sial_fl, "s", ms=4.2, mfc=GS, mec=GS, mew=0.5, zorder=4); a.plot(xb, r.sial_in, "s", ms=4.2, mfc="white" if hollow else XRF, mec=XRF, mew=0.9 if hollow else 0.5, zorder=5)
    lost = r.auc < .5
    if lost or hollow:
        fg.add_patch(FancyBboxPatch((x0 + 0.5, 36.8), CW - 1.0, 3.6, boxstyle="round,pad=0,rounding_size=0.7", fc="#111111" if lost else "white", ec="#111111", lw=0.7))
    pw = f"{np.floor(100 * r.auc + 0.5):.0f}%"
    fg.text(x0 + CW / 2, 38.6, pw, fontsize=9, fontweight="bold", ha="center", va="center", color="white" if lost else "#111111")
lab(38.7, "pairs won by\nthe candidate")
# worked example and the chemical step
a.text(xs[0] + 4.3, T.sial_fl[0], "3.6", fontsize=7, ha="left", va="center"); a.text(xs[0] + 5.0, T.sial_in[0], "12.8", fontsize=7, ha="right", va="center")
i = 12; sand, shale, up, dn = BAGS[KEY[i]]
a.text(xs[i] + 2.4, np.median(up), "above", fontsize=7, ha="left", va="center", color="#4A535C"); a.text(xs[i] + 2.4, np.median(dn), "below", fontsize=7, ha="left", va="center", color="#4A535C")

# ---------------------------------------------------------------- (b) mud log and photographs
letter(fig, 1, 35.7, "(b)"); msg(fig, 6.4, 33.0, "A thick candidate seldom gives a bag of pure sand")
fg.plot([XR - 5, XR], [33.2] * 2, color=BLACK, lw=1.6, solid_capstyle="butt"); fg.text(XR - 6, 33.3, "photographs natural size; bar 5 mm", fontsize=7, ha="right", va="center")
YM, HM = 28.3, 3.3
for i, r in T.iterrows():
    n = np.isnan(r.logged_sand)
    if not n:
        fg.add_patch(Rectangle((xs[i], YM), CW, HM, fc="white", ec="none")); fg.add_patch(Rectangle((xs[i], YM), CW * r.logged_sand / 100, HM, fc=SANDC, ec="none"))
        fg.add_patch(Rectangle((xs[i], YM), CW, HM, fc="none", ec="#111111", lw=0.4))
    fg.text(xs[i] + CW / 2, YM + HM / 2 - 0.05, LOGGED[i], fontsize=7.5, ha="center", va="center", color=REF if n else "#111111", fontweight="normal" if n else "bold")
lab(YM + HM / 2, "sand in mud log")
PX, hP = 140.0, 12.8
for col, y, t, fc in (("photo_in", 14.5, "bag from the\ncandidate", SANDC), ("photo_fl", 1.0, "bag from\nthe shale", SHALEC)):
    fg.add_patch(Rectangle((X0 - 17.6, y), 16.8, hP, fc=fc, ec="none")); fg.text(X0 - 9.2, y + hP / 2, t, fontsize=7.5, ha="center", va="center", linespacing=1.15)
    for i, r in T.iterrows():
        im = Image.open(T9 / f"Wells/{r.well}/DRILLING/{r.well}_CUTTINGS_PHOTO_M_{int(round(r[col] * 100))}_W_1.JPG").convert("RGB")
        assert im.size == (6000, 4000)
        cw, ch = round(CW * PX), round(hP * PX); ox, oy = 3000 - cw // 2, 2000 - ch // 2
        im = im.crop((ox, oy, ox + cw, oy + ch)).resize((round(CW / 25.4 * 600), round(hP / 25.4 * 600)), Image.LANCZOS)
        p = axes(fig, xs[i], y, CW, hP); p.imshow(np.asarray(im), interpolation="none", aspect="auto"); p.set_xticks([]); p.set_yticks([])
        for s in p.spines.values():
            s.set_visible(True); s.set_linewidth(0.5); s.set_color(BLACK)
save4(fig, "Fig_fourteen_sands", tiff=True, eps=False)
