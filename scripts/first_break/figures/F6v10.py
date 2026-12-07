"""F6 (v5): boldest calls. (a) In each held-out well, of all pairs of bags at most 50 m apart, the pair the photograph model separates most
(largest difference in prediction, depth trend removed). Photographs: frame centre, one scale, unretouched. Right = the bag called more siliceous has the higher
measured Si/Al relative to the well (trend removed; the raw ratio agrees in all eleven). (b) Mean measured percentile of all bags in ten groups of predicted rank.
(c) Share of top-fifth picks that are in the measured top fifth. Everything is recomputed from F3_series.csv, pixel_share.csv, 28_features.csv and the XRF files,
and asserted against the stored results. Exploratory."""
import json
import lasio
import pandas as pd
from matplotlib.patches import FancyBboxPatch, Rectangle
import matplotlib.patheffects as pe
from scipy.stats import rankdata, spearmanr
from style5 import *

half = lambda v, d=0: np.floor(v * 10 ** d + 0.5) / 10 ** d
S = pd.read_csv(SRC / "data/F3_series.csv")
B = pd.read_csv(SRC / "data/pixel_share.csv").merge(S, on=["well", "depth_m"])
assert len(S) == len(B) == 2021 and B.well.nunique() == 11


def highpass(d, v, h=50.0, gap=30.0):
    """v minus the running median of the bags within h metres; the series is cut at gaps (same rule as 52_v7_photo_to_xrf.highpass)."""
    sid = np.r_[0, np.cumsum(np.diff(d) > gap)]
    return np.array([v[k] - np.median(v[(sid == sid[k]) & (np.abs(d - d[k]) <= h)]) for k in range(len(v))])


# ---------------------------------------------------------------- simple colour: mean L*, a*, b* (ten wells teach, the eleventh is the exam)
LAB = ["lab_L_mean", "lab_a_mean", "lab_b_mean"]
f = pd.read_csv(WORK / "28_features.csv", usecols=["well", "depth_m", "tile"] + LAB)
med = f.groupby(["well", "depth_m"], as_index=False)[LAB].median()
ref = f[f.tile == "r1c1"].groupby(["well", "depth_m"], as_index=False)[LAB].first().rename(columns={c: "ref_" + c for c in LAB})
B = B.merge(med, on=["well", "depth_m"], how="left").merge(ref, on=["well", "depth_m"], how="left")
X = np.full((len(B), 3), np.nan)
for w in B.well.unique():
    m = (B.well == w).values
    R = B.loc[m, ["ref_" + c for c in LAB]].values
    X[m] = (B.loc[m, LAB].values - R.mean(0)) / R.std(0)
assert np.isfinite(X).all()
B["colour"] = np.nan
for w in B.well.unique():                                   # ridge, alpha 1, standardised on the training wells
    te = (B.well == w).values
    mu, sd, yb = X[~te].mean(0), X[~te].std(0), B.T1[~te].mean()
    Z = (X[~te] - mu) / sd
    B.loc[te, "colour"] = (X[te] - mu) / sd @ np.linalg.solve(Z.T @ Z + np.eye(3), Z.T @ (B.T1[~te].values - yb)) + yb

rows, pairs, curve = [], [], []
for w, g in B.groupby("well"):
    g = g.sort_values("depth_m").reset_index(drop=True)
    d = g.depth_m.values
    hy, hn = highpass(d, g.T1.values), highpass(d, g.pred_RD.values)
    assert max(np.abs(hy - g.hp_meas).max(), np.abs(hn - g.hp_pred).max()) < 1e-9
    r = dict(well=w)
    for k, h in (("photo", hn), ("pixel", highpass(d, g.bright_lowsat_frac.values)), ("colour", highpass(d, g.colour.values))):
        top = h >= np.quantile(h, .8)
        r[f"rho_{k}"], r[f"hit_{k}"] = spearmanr(hy, h)[0], ((hy >= np.quantile(hy, .8)) & top).sum() / top.sum()
    i, j = np.triu_indices(len(d), 1)
    near = np.abs(d[i] - d[j]) <= 50
    i, j = i[near], j[near]
    s = np.sign(hy[i] - hy[j]) * np.sign(hn[i] - hn[j])
    r["pair"] = (s[s != 0] > 0).mean()
    rows.append(r)
    dif = np.abs(hn[i] - hn[j])
    k = int(np.argmax(dif))
    assert (dif == dif[k]).sum() == 1
    a, b = (i[k], j[k]) if hn[i[k]] > hn[j[k]] else (j[k], i[k])
    pairs.append(dict(well=w, hi=d[a], lo=d[b], dif=dif[k], ok=bool(hy[a] > hy[b])))
    pm = (rankdata(hy) - .5) / len(g) * 100
    grp = np.minimum((rankdata(hn, method="ordinal").astype(int) - 1) * 10 // len(g), 9)
    curve.append([pm[grp == c].mean() for c in range(10)])
T = pd.DataFrame(rows).set_index("well")
P = pd.DataFrame(pairs).sort_values("dif", ascending=False)
curve = np.array(curve)
M = curve.mean(0)

# ---------------------------------------------------------------- asserts against the stored results and the XRF files
U = pd.read_csv(OUT.parent / "analysis/e_user_numbers.csv", index_col=0)
E = json.load(open(RES / "v7/step1_extra_checks.json"))["colour mean L*a*b*"]
assert np.abs(T.hit_photo - U.hit20).max() < 1e-9 and np.abs(T.rho_photo - U.rho).max() < 1e-9 and np.abs(T.pair - U.pair_hp).max() < 1e-9
assert max(abs(T.rho_colour[w] - v) for w, v in E["per_well"].items()) < 6e-5
assert [int(half(100 * T[c].median())) for c in ("hit_photo", "hit_pixel", "hit_colour")] == [41, 45, 41] and half(100 * T.pair.median()) == 61
assert (int(half(M[0])), int(half(M[-1]))) == (31, 67) and P.ok.sum() == 9 and set(P.well[~P.ok]) == {"34_7-1", "34_8-3"}
SIAL = {}
for p in P.itertuples():
    x = lasio.read(str(T9 / f"Wells/{p.well}/DRILLING/{p.well}_CUTTINGS_XRF_1.LAS"), engine="normal").df()
    x.index = np.round(x.index.values.astype(float), 2)
    for q in (p.hi, p.lo):
        SIAL[p.well, q] = x.SI[q] / x.AL[q]
        print(f"{p.well:9s} {q:6.0f} m  Si/Al {SIAL[p.well, q]:5.2f}  Si {x.SI[q]/1e4:.1f} Al {x.AL[q]/1e4:.2f} Ca {x.CA[q]/1e4:.2f} Fe {x.FE[q]/1e4:.1f} %", "right" if p.ok else "wrong", round(p.dif, 2))
    assert (SIAL[p.well, p.hi] > SIAL[p.well, p.lo]) == p.ok
print(T.round(2).to_string()); print("ten groups", M.round(0))

# ---------------------------------------------------------------- figure
W, H = 170, 90
fig = figure(W, H)
txt = lambda x, y, s, **k: fig.text(x / W, y / H, s, **{"fontsize": 7, "ha": "left", "va": "center", "color": "#111111", **k})
X0, GAP, SPLIT, TW, TH, MAG = 15.2, 0.6, 3.4, 13.2, 13.4, 1.5
xs, x = [], X0
P = pd.concat([P[P.ok], P[~P.ok]]).reset_index(drop=True)   # right, then wrong; boldest first in each
for k in range(11):
    xs.append(x); x += TW + GAP + (SPLIT if k == 8 else 0)
print("right edge", xs[-1] + TW)
letter(fig, 0.6, H - 0.5, "(a)"); msg(fig, 6.6, H - 3.3, "Boldest calls: nine of eleven right")
txt(W - 0.6, H - 2.5, "each well's two bags, at most 50 m apart, that the network separates most", color=REF, ha="right")
yN, yD = H - 8.2, H - 11.2
y1 = H - 13.0 - TH; yS1 = y1 - 2.3
y2 = y1 - 4.6 - TH; yS2 = y2 - 2.3
yV = yS2 - 4.4
txt(X0 - 1.6, yD + 0.4, "depth (m),\nsiliceous/\nclay-rich", ha="right", color=REF, linespacing=1.05)
for yy, s in ((y1 + TH / 2, "called\nsiliceous"), (y2 + TH / 2, "called\nclay-rich")):
    txt(X0 - 1.6, yy, s, ha="right", fontsize=7.5, color=PTEXT, linespacing=1.15, fontweight="bold")
for yy in (yS1, yS2):
    txt(X0 - 1.6, yy, "Si/Al", ha="right", fontsize=7.5)
txt(X0 - 1.6, yV, "verdict", ha="right", fontsize=7.5)
n = int(round(TW / MAG * 140)), int(round(TH / MAG * 140))
for k, p in P.iterrows():
    xc = xs[k] + TW / 2
    txt(xc, yN, name(p.well), ha="center", fontsize=7.5, fontweight="bold")
    txt(xc, yD, f"{p.hi:.0f}/{p.lo:.0f}", ha="center", color=REF)
    v = SIAL[p.well, p.hi], SIAL[p.well, p.lo]
    for q, yp, ys, me, ot in ((p.hi, y1, yS1, v[0], v[1]), (p.lo, y2, yS2, v[1], v[0])):
        im = Image.open(T9 / f"Wells/{p.well}/DRILLING/{p.well}_CUTTINGS_PHOTO_M_{int(round(q * 100))}_W_1.JPG").convert("RGB")
        assert im.size == (6000, 4000)
        c = im.crop((3000 - n[0] // 2, 2000 - n[1] // 2, 3000 + n[0] // 2, 2000 + n[1] // 2)).resize((int(TW / 25.4 * 600), int(TH / 25.4 * 600)), Image.LANCZOS)
        a = axes(fig, xs[k], yp, TW, TH); a.imshow(np.asarray(c), aspect="auto", interpolation="none"); a.axis("off")
        assert f"{v[0]:.1f}" != f"{v[1]:.1f}"
        txt(xc, ys, f"{half(me, 1):.1f}", ha="center", fontsize=9, fontweight="bold" if me > ot else "normal")
    if p.ok:
        txt(xc, yV, "right", ha="center", fontsize=7.5)
    else:
        fig.add_artist(FancyBboxPatch(((xc - 4.4) / W, (yV - 1.55) / H), 8.8 / W, 3.1 / H, boxstyle="round,pad=0,rounding_size=0.006", mutation_aspect=W / H, fc="#111111", ec="none"))
        txt(xc, yV, "wrong", ha="center", fontsize=7.5, color="white", fontweight="bold")
L = 3 * MAG                                                 # 3 mm scale bar on the first photograph
fig.add_artist(Rectangle(((xs[0] + TW - L - 1.2) / W, (y2 + 0.9) / H), L / W, 0.75 / H, fc="white", ec="#111111", lw=0.4, zorder=10))
txt(xs[0] + TW - 1.2 - L / 2, y2 + 2.95, "3 mm", ha="center", color="white", zorder=11, path_effects=[pe.withStroke(linewidth=1.4, foreground="#111111")])
txt(X0, yV - 4.3, "Boldest first, wrong calls last. Over every pair of bags at most 50 m apart, not only the boldest, the network is right 61% of the time.", color=REF)

# (b) percentile curve
yT, yB, hB = 27.6, 8.4, 16.8
letter(fig, 0.6, yT + 2.8, "(b)"); msg(fig, 6.6, yT, "The higher the call, the higher the Si/Al")
a = axes(fig, X0, yB, 62, hB); xx = np.arange(1, 11)
for c in curve:
    a.plot(xx, c, color="#C9CDD2", lw=0.6, zorder=1)
a.axhline(50, color=REF, lw=0.6, ls=(0, (4, 3)), zorder=2)
a.plot(xx, M, color=XRF, lw=1.6, marker="s", ms=4, mfc=XRF, mec="white", mew=0.5, zorder=3)
a.set_xlim(-0.35, 10.5); a.set_ylim(10, 83); a.set_yticks([25, 50, 75]); a.set_xticks([1, 10]); a.set_xticklabels(["lowest tenth", "highest tenth"])
for t, ha in zip(a.get_xticklabels(), ("left", "right")):
    t.set_ha(ha); t.set_color(PTEXT)
a.set_ylabel("local Si/Al\n(percentile)", linespacing=1.05)
txt(X0 + 33.6, yB - 2.75, "network's call", ha="center", color=PTEXT, fontsize=7.5)
q = lambda v: yB + (v - 10) / 73 * hB
txt(X0 + 63.0, q(M[-1]), f"{half(M[-1]):.0f}", fontsize=9, fontweight="bold")
txt(X0 + 6.6, q(M[0]), f"{half(M[0]):.0f}", fontsize=9, fontweight="bold", ha="right")
txt(X0 + 63.0, q(50), "chance", color=REF)

# (c) hit rate
XC, WC = 113.0, 45.0
letter(fig, 90, yT + 2.8, "(c)"); msg(fig, 96, yT, "Two picks in five are right; chance, one in five")
a = axes(fig, XC, yB, WC, hB); a.set_xlim(0, 70); a.set_ylim(2.6, -0.6)
a.axvline(20, color=REF, lw=0.6, ls=(0, (4, 3)), zorder=1)
KIND = [("photo", "network", "o", PHOTO, "#EDB48C", PTEXT, 6.0), ("pixel", "bright-pixel\nshare", "^", COLOUR, "#9CC4E0", COLOUR, 6.2), ("colour", "mean colour", "D", COLOUR, "#9CC4E0", COLOUR, 5.0)]
for r, (k, lab, mk, c, pale, tc, ms) in enumerate(KIND):
    v = 100 * T[f"hit_{k}"].sort_values().values
    o = np.zeros(11)                                        # wells with equal values are stacked
    for m in range(1, 11):
        o[m] = o[m - 1] + 1 if v[m] - v[m - 1] < 1.2 else 0
    a.plot(v, r + 0.12 - 0.17 * o, ls="", marker=mk, ms=2.9, mfc=pale, mec="white", mew=0.3, zorder=2)
    a.plot(np.median(v), r + 0.12, marker=mk, ms=ms, mfc=c, mec="white", mew=0.6, zorder=4)
    yr = yB + hB * (1 - (r + 0.6) / 3.2)
    txt(XC - 1.6, yr, lab, ha="right", fontsize=7.5, color=tc, linespacing=1.0)
    txt(XC + WC + 1.5, yr, f"{half(np.median(v)):.0f}%", fontsize=9, fontweight="bold", color=tc)
a.spines["left"].set_visible(False); a.set_yticks([]); a.set_xticks([0, 20, 40, 60]); a.set_xticklabels(["0", "20", "40", "60"])
a.set_xlabel("top-fifth picks that belong in the top fifth (%)")
txt(XC + 20 / 70 * WC - 0.8, yB + hB - 0.6, "chance", color=REF, ha="right")
for yy, t in ((yB - 2.6, "small: one well"), (yB - 5.6, "large: median")):
    txt(90, yy, t, color=REF)
save4(fig, "Fig_boldest_calls", tiff=True, eps=False)
