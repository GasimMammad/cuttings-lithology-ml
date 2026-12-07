"""F7 (v5): one pixel count. (a) Each well's pair of bags at most 50 m apart with the largest contrast in measured Si/Al (depth trend removed): the two largest
contrasts of eleven, and the failure 34/8-3. Above, the real photograph, unretouched; below, the same photograph darkened to grey, with the counted pixels white
(HSV value > 0.70, saturation < 0.25, photograph reduced 3 x 3 as in the feature). Window: frame centre, 12.2 x 10.5 mm, shown x2. Printed
share: the whole bag's stored value (median of 16 tiles), the one scored 0.30. (b) Agreement in eleven held-out wells.
(c) Six element ratios. Everything asserted against the stored results. The pixel count is exploratory."""
import json
import lasio
import matplotlib.patheffects as pe
import pandas as pd
from matplotlib.colors import rgb_to_hsv
from matplotlib.patches import FancyBboxPatch, Rectangle
from scipy.stats import spearmanr
from style5 import *

half = lambda v, d=0: np.floor(v * 10 ** d + 0.5) / 10 ** d
S = pd.read_csv(SRC / "data/F3_series.csv")
B = pd.read_csv(SRC / "data/pixel_share.csv").merge(S, on=["well", "depth_m"])
assert len(S) == len(B) == 2021 and B.well.nunique() == 11


def highpass(d, v, h=50.0, gap=30.0):
    sid = np.r_[0, np.cumsum(np.diff(d) > gap)]
    return np.array([v[k] - np.median(v[(sid == sid[k]) & (np.abs(d - d[k]) <= h)]) for k in range(len(v))])


def xrf(w):
    x = lasio.read(str(T9 / f"Wells/{w}/DRILLING/{w}_CUTTINGS_XRF_1.LAS"), engine="normal").df()
    x.index = np.round(x.index.values.astype(float), 2)
    return x


# ---------------------------------------------------------------- pairs and scores
rp, pairs = {}, []
for w, g in B.groupby("well"):
    g = g.sort_values("depth_m").reset_index(drop=True)
    d, hy = g.depth_m.values, highpass(g.depth_m.values, g.T1.values)
    assert np.abs(hy - g.hp_meas).max() < 1e-9
    rp[w] = spearmanr(hy, highpass(d, g.bright_lowsat_frac.values))[0]
    i, j = np.triu_indices(len(d), 1)
    near = np.abs(d[i] - d[j]) <= 50
    i, j = i[near], j[near]
    dif = np.abs(hy[i] - hy[j])
    k = int(np.argmax(dif))
    assert (dif == dif[k]).sum() == 1
    a, b = (i[k], j[k]) if hy[i[k]] > hy[j[k]] else (j[k], i[k])
    x = xrf(w)
    v = {q: (x.SI[q] / x.AL[q], x.AL[q] / 1e4, x.CA[q] / 1e4, x.SI[q] / 1e4) for q in (d[a], d[b])}
    pairs.append(dict(well=w, hi=d[a], lo=d[b], dif=dif[k], phi=100 * g.bright_lowsat_frac[a], plo=100 * g.bright_lowsat_frac[b], v=v))
    print(f"{w:9s} {d[b]:.0f} -> {d[a]:.0f} m, contrast {dif[k]:.2f}, Si/Al {v[d[b]][0]:.1f} -> {v[d[a]][0]:.1f}, count {pairs[-1]['plo']:.2f} -> {pairs[-1]['phi']:.2f} %, Al {v[d[b]][1]:.1f} -> {v[d[a]][1]:.1f}, Ca {v[d[b]][2]:.1f} -> {v[d[a]][2]:.1f}")
P = pd.DataFrame(pairs).sort_values("dif", ascending=False).set_index("well")
assert list(P.index[:2]) == ["24_9-4", "34_7-4"] and set(P.index[P.phi <= P.plo]) == {"34_7-10", "34_8-3"}
SHOW = [("24_9-4", 1333, 1366), ("34_7-4", 1150, 1100), ("34_8-3", 1320, 1340)]
assert all((P.lo[w], P.hi[w]) == (a, b) for w, a, b in SHOW)
assert [f"{half(P.v[w][q][0], 1):.1f}" for w, a, b in SHOW for q in (a, b)] == ["2.7", "19.0", "3.6", "18.1", "4.7", "6.8"]
# siliceous bags: quartz-rich (Si 41%, Al 2.2-2.3% is far above the lowest readings, Ca below 1%); the failure: Ca 17%, Si 5%, 18 m below the 13 3/8 in shoe at 1302 m
for w, q in (("24_9-4", 1366), ("34_7-4", 1100)):
    sa, al, ca, si = P.v[w][q]
    assert al > 2.1 and ca < 0.7 and si > 41
sa, al, ca, si = P.v["34_8-3"][1320]
assert half(ca) == 17 and half(si) == 5 and half(al, 1) == 1.0
SH = pd.read_csv(RES / "v3/shoe_cement_check.csv").set_index(["well", "depth_m"])
assert SH.loc[("34_8-3", 1320.0), "m_below_shoe"] == 18

S1 = json.load(open(RES / "v7/step1_results.json"))
pw = pd.read_csv(RES / "v7/step1_per_well.csv", index_col=0)
E = json.load(open(RES / "v7/step1_extra_checks.json"))["colour mean L*a*b*"]
SC = {"photo": pw["primary"].dropna().values, "pixel": np.array(list(rp.values())), "colour": np.array(list(E["per_well"].values()))}
two = lambda v: f"{half(v, 2):.2f}"
assert all(len(v) == 11 for v in SC.values()) and [two(S1["primary"]["median_rho"]), two(np.median(SC["pixel"])), two(E["median_rho"])] == ["0.32", "0.30", "0.23"]
MED = {"photo": S1["primary"]["median_rho"], "pixel": np.median(SC["pixel"]), "colour": E["median_rho"]}

A = json.load(open(RES / "v8/A_results.json"))
apw = pd.read_csv(RES / "v8/A_per_well.csv", index_col=0, header=[0, 1])
EL = [("SI", "silica (Si/Al)", "0.32"), ("FE", "iron (Fe/Al)", "0.28"), ("TI", "titanium (Ti/Al)", "0.27"), ("K", "potassium (K/Al)", "0.20"), ("CA", "calcium (Ca/Al)", "0.19"), ("ZR", "zirconium (Zr/Al)", "0.10")]
EROWS = []
for e, lab, pr in EL:
    v = (pw["primary"] if e == "SI" else apw[(e, "rho")]).dropna().values
    r = S1["primary"] if e == "SI" else A[f"{e}/Al"]["rho"]
    assert len(v) == 11 and abs(np.median(v) - r["median_rho"]) < 6e-5 and two(r["median_rho"]) == pr and r["boot95_median"][0] < r["median_rho"] < r["boot95_median"][1]
    EROWS.append((lab, v, r["median_rho"], r["boot95_median"])); print(lab, pr, np.round(r["boot95_median"], 2), "positive wells", (v > 0).sum())


# ---------------------------------------------------------------- photographs
def mask(im):
    sm = np.asarray(im.resize((im.width // 3, im.height // 3), Image.LANCZOS)).astype(float) / 255
    h = rgb_to_hsv(sm)
    return sm, (h[..., 2] > .70) & (h[..., 1] < .25)


def window(w, q, share, cw, ch):
    im = Image.open(T9 / f"Wells/{w}/DRILLING/{w}_CUTTINGS_PHOTO_M_{int(round(q * 100))}_W_1.JPG").convert("RGB")
    assert im.size == (6000, 4000)
    x, y = 3000 - cw // 2, 2000 - ch // 2                    # frame centre
    cr = im.crop((x, y, x + cw, y + ch))
    sm, m = mask(cr)
    print(f"  {w} {q:.0f} m: bag {share:.2f} %, frame centre shown {100 * m.mean():.2f} %")
    return cr, sm, m


W, H = 170, 105
fig = figure(W, H)
txt = lambda x, y, s, **k: fig.text(x / W, y / H, s, **{"fontsize": 7, "ha": "left", "va": "center", "color": "#111111", **k})
X0, MAG, TW, TH, G, SPLIT = 15.8, 2.0, 24.35, 21.0, 0.6, 3.0
cw, ch = 3 * int(round(TW / MAG * 140 / 3)), 3 * int(round(TH / MAG * 140 / 3))
xs = [X0 + p * (2 * TW + G + SPLIT) + k * (TW + G) for p in range(3) for k in range(2)]
print("right edge", xs[-1] + TW, "window px", cw, ch)
letter(fig, 0.6, H - 0.5, "(a)"); msg(fig, 6.6, H - 3.3, "Siliceous bags hold more bright pixels")
txt(W - 0.6, H - 2.5, "true in nine wells of eleven; shown: the two largest contrasts and one of two failures", color=REF, ha="right")
yN, yS = H - 8.2, H - 12.4
y1 = H - 14.8 - TH; y2 = y1 - G - TH
yP, yV = y2 - 2.7, y2 - 6.9
txt(X0 - 1.6, yV + 0.6, "(whole bag)", ha="right", color=REF)
txt(X0 - 1.6, yS, "Si/Al", ha="right", fontsize=7.5)
txt(X0 - 1.6, y1 + TH / 2, "photograph", ha="right", fontsize=7.5, linespacing=1.15)
txt(X0 - 1.6, y2 + TH / 2, "counted\nin white", ha="right", fontsize=7.5, linespacing=1.15, color=COLOUR)
txt(X0 - 1.6, yP, "bright pixels", ha="right", fontsize=7, color=COLOUR)
k = 0
for w, a0, b0 in SHOW:
    for q, sh in ((a0, P.plo[w]), (b0, P.phi[w])):
        cr, sm, m = window(w, q, sh, cw, ch)
        dim = np.repeat(sm.mean(-1, keepdims=True) * .28, 3, -1)
        out = np.where(m[..., None], 1.0, dim)
        for arr, yy in ((np.asarray(cr.resize((int(TW / 25.4 * 600), int(TH / 25.4 * 600)), Image.LANCZOS)), y1), (out, y2)):
            a = axes(fig, xs[k], yy, TW, TH); a.imshow(arr, aspect="auto", interpolation="none"); a.axis("off")
        xc = xs[k] + TW / 2
        big = P.v[w][q][0] == max(P.v[w][t][0] for t in (a0, b0))
        txt(xc, yS, f"{half(P.v[w][q][0], 1):.1f}", ha="center", fontsize=9, fontweight="bold" if big else "normal")
        txt(xc, yP, "under 0.1%" if sh < 0.1 else f"{half(sh, 1):.1f}%" if sh < 10 else f"{half(sh):.0f}%", ha="center", fontsize=9, color=COLOUR, fontweight="bold" if sh == max(P.plo[w], P.phi[w]) else "normal")
        txt(xc, yN, f"{name(w)}, {q} m", ha="center", fontsize=7.5, fontweight="bold")
        k += 1
    xm = xs[k - 1] - G / 2
    if w != "34_8-3":
        txt(xm, yV, "right: loose pale grains" if w == "34_7-4" else "right: pale grains among chips", ha="center", fontsize=7.5)
    else:
        xw = xm - 24.0
        fig.add_artist(FancyBboxPatch((xw / W, (yV - 1.55) / H), 8.8 / W, 3.1 / H, boxstyle="round,pad=0,rounding_size=0.006", mutation_aspect=W / H, fc="#111111", ec="none"))
        txt(xw + 4.4, yV, "wrong", ha="center", fontsize=7.5, color="white", fontweight="bold")
        txt(xw + 10, yV, "probably cement: calcium 17%", fontsize=7.5)
L = 3 * MAG
fig.add_artist(Rectangle(((xs[0] + TW - L - 1.2) / W, (y1 + 1.0) / H), L / W, 0.8 / H, fc="white", ec="#111111", lw=0.4, zorder=10))
txt(xs[0] + TW - 1.2 - L / 2, y1 + 3.1, "3 mm", ha="center", color="white", zorder=11, path_effects=[pe.withStroke(linewidth=1.4, foreground="#111111")])

# (b) scores
yT, yB, hB = 34.2, 8.6, 22.8
XB, WB = 20.0, 46.0
letter(fig, 0.6, yT + 2.8, "(b)"); msg(fig, 6.6, yT, "The bright-pixel share nearly matches the network")
a = axes(fig, XB, yB, WB, hB); a.set_xlim(-0.02, 0.6); a.set_ylim(2.6, -0.6)
KIND = [("photo", "network", "o", PHOTO, "#EDB48C", PTEXT, 6.4), ("pixel", "bright-pixel\nshare", "^", COLOUR, "#9CC4E0", COLOUR, 6.6), ("colour", "mean colour", "D", COLOUR, "#9CC4E0", COLOUR, 5.2)]
for r, (key, lab, mk, c, pale, tc, ms) in enumerate(KIND):
    v = np.sort(SC[key]); o = np.zeros(11)
    for t in range(1, 11):
        o[t] = o[t - 1] + 1 if v[t] - v[t - 1] < 0.010 else 0
    a.plot(v, r - 0.17 * o, ls="", marker=mk, ms=3.2, mfc=pale, mec="white", mew=0.3, zorder=2)
    a.plot(MED[key], r, marker=mk, ms=ms, mfc=c, mec="white", mew=0.6, zorder=4)
    yr = yB + hB * (1 - (r + 0.6) / 3.2)
    txt(XB - 1.6, yr, lab, ha="right", fontsize=7.5, color=tc, linespacing=1.0)
    txt(XB + WB + 1.5, yr, two(MED[key]), fontsize=9, fontweight="bold", color=tc)
a.spines["left"].set_visible(False); a.set_yticks([]); a.set_xticks([0, 0.2, 0.4, 0.6]); a.set_xticklabels(["0", "0.2", "0.4", "0.6"])
a.axvline(0, color=REF, lw=0.6, ls=(0, (4, 3)), zorder=1)
a.set_xlabel("agreement (0 none, 1 perfect)")

for yy, t in ((yB - 2.6, "small: one well"), (yB - 5.6, "large: median")):
    txt(0.6, yy, t, color=REF)

# (c) six elements
XC, WC = 112.0, 47.0
letter(fig, 86, yT + 2.8, "(c)"); msg(fig, 92, yT, "Iron and calcium follow too, more weakly")
a = axes(fig, XC, yB, WC, hB); n = len(EROWS); a.set_xlim(-0.17, 0.6); a.set_ylim(n - 0.45, -0.55)
for i, (lab, v, m, ci) in enumerate(EROWS):
    if i % 2 == 0:
        fig.add_artist(Rectangle((86 / W, (yB + hB * (1 - (i + 1.0 + 0.05) / n)) / H), 83.4 / W, hB / n / H, fc="#F3F5F6", ec="none", zorder=-5))
    a.vlines(v, i - 0.27, i + 0.27, color="#EDB48C", lw=0.9, zorder=2)
    a.plot(ci, [i, i], color=PHOTO, lw=1.2, zorder=3, solid_capstyle="butt")
    a.plot(m, i, marker="o", ms=5, mfc=PHOTO, mec="white", mew=0.5, zorder=4)
    yr = yB + hB * (1 - (i + 0.55) / n)
    txt(XC - 1.6, yr, lab, ha="right", fontsize=7.5)
    txt(XC + WC + 1.5, yr, two(m), fontsize=9, fontweight="bold", color=PTEXT)
    if lab.startswith("titanium"):
        a.text(0.6, i, "overlaps Ba", fontsize=7, color=REF, ha="right", va="center")
a.axvline(0, color=REF, lw=0.6, ls=(0, (4, 3)), zorder=1); a.patch.set_visible(False)
a.spines["left"].set_visible(False); a.set_yticks([]); a.set_xticks([0, 0.2, 0.4, 0.6]); a.set_xticklabels(["0", "0.2", "0.4", "0.6"])
a.set_xlabel("agreement (0 none, 1 perfect)")
for yy, t in ((yB - 2.6, "tick: one well"), (yB - 5.6, "line: 95% interval")):
    txt(87, yy, t, color=REF)
save4(fig, "Fig_bright_pixel_share", tiff=True, eps=False)
