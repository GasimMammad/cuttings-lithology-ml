"""Fig_remove_the_trend (v5). (a) 34/7-6, the well whose two scores print the same as the eleven-well medians: real photograph strip, Si/Al
measured and predicted, as measured and after subtracting +/-50 m running medians; (b) eleven wells; (c) agreement with the chemistry of
the bags above and below. Every number recomputed from v7/step1_predictions.csv (recipe of script 52) and asserted against stored values.
Optional: F4_CACHE=<dir> keeps the photo slices between runs (never on T9)."""
import json, os
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from scipy.stats import spearmanr
from style5 import *

# ---------------------------------------------------------------- numbers (as F4v4)
def stretches(d, gap=30.0):
    o = np.argsort(d, kind="stable"); brk = np.r_[False, np.diff(d[o]) > gap]
    sid = np.empty(len(d), int); sid[o] = np.cumsum(brk); return sid

def trend(d, v, half=50.0):
    sid = stretches(d); out = np.full(len(v), np.nan)
    for k in range(len(d)):
        m = (sid == sid[k]) & (d >= d[k] - half) & (d <= d[k] + half)
        out[k] = np.nanmedian(v[m])
    return out

rho = lambda a, b: float(spearmanr(a, b)[0])
P = pd.read_csv(WORK / "v7/step1_predictions.csv"); P = P[P.in_S & P.T1.notna() & P.pred_RD.notna()].copy()
WELLS = sorted(P.well.unique()); assert len(P) == 2021 and len(WELLS) == 11
for w, g in P.groupby("well"):
    d = g.depth_m.values
    for a, b in (("T1", "tm"), ("pred_RD", "tp")):
        P.loc[g.index, b] = trend(d, g[a].values)
P["rm"], P["rp"] = P.T1 - P.tm, P.pred_RD - P.tp
raw = pd.Series({w: rho(g.T1, g.pred_RD) for w, g in P.groupby("well")})
res = pd.Series({w: rho(g.rm, g.rp) for w, g in P.groupby("well")})
J = json.load(open(RES / "v7/step1_results.json")); stored = pd.read_csv(RES / "v7/step1_per_well.csv", index_col=0)
for w in WELLS:
    assert abs(raw[w] - J["sens unfiltered"]["per_well"][w]) < 6e-5 and abs(raw[w] - stored.loc[w, "sens unfiltered"]) < 6e-5, w
    assert abs(res[w] - J["primary"]["per_well"][w]) < 6e-5 and abs(res[w] - stored.loc[w, "primary"]) < 6e-5, w
assert abs(raw.median() - J["sens unfiltered"]["median_rho"]) < 1e-9 and abs(res.median() - J["primary"]["median_rho"]) < 1e-9
S3 = pd.read_csv(DATA / "F3_series.csv").merge(P, on=["well", "depth_m"]); assert len(S3) == 2021
assert np.abs(S3.hp_meas - S3.rm).max() < 1e-9 and np.abs(S3.hp_pred - S3.rp).max() < 1e-9
A2 = json.load(open(WORK / "first_break/analysis/a2_controls.json"))
P["zd"] = P.groupby("well").depth_m.transform(lambda v: (v - v.mean()) / v.std(ddof=0))
dep = pd.Series({w: np.sign(np.polyfit(P.zd[P.well != w], P.T1[P.well != w], 1)[0]) * rho(g.depth_m, g.T1) for w, g in P.groupby("well")})
assert abs(dep.median() - A2["depth_only_deg1"]["unfiltered_median"]) < 1e-6

def lagprof(g, lags=range(-5, 6)):
    """as script 52 lag_profile: rho(photo k, chemistry k+m); rho(0) x autocorrelation of the chemistry. m > 0: chemistry of a deeper bag."""
    g = g.sort_values("depth_m"); sid = stretches(g.depth_m.values); p, y = g.rp.values, g.rm.values; o = {}
    for m in lags:
        a, b, c = [], [], []
        for s in np.unique(sid):
            ix = np.flatnonzero(sid == s)
            if len(ix) <= abs(m): continue
            i0, i1 = ix[max(0, -m):len(ix) - max(0, m)], ix[max(0, m):len(ix) - max(0, -m)]
            a.append(p[i0]); b.append(y[i1]); c.append(y[i0])
        a, b, c = map(np.concatenate, (a, b, c)); o[m] = (rho(a, b), rho(c, b))
    return o

LP = {w: lagprof(g) for w, g in P.groupby("well")}; LAG = np.arange(-5, 6)
obs = np.array([np.median([LP[w][m][0] for w in WELLS]) for m in LAG]); null = np.array([np.median([LP[w][m][1] * LP[w][0][0] for w in WELLS]) for m in LAG])
for i, m in enumerate(LAG):
    assert abs(obs[i] - J["lag_profile"]["median_rho_by_lag"][str(m)]) < 6e-5 and abs(null[i] - J["lag_profile"]["median_noskill_by_lag"][str(m)]) < 6e-5, m
two = lambda v: f"{np.floor(abs(v) * 100 + 0.5) / 100:.2f}"
MR, MF, MD = two(raw.median()), two(res.median()), two(dep.median())
LAB = {m: two(obs[m + 5]) for m in (-1, 0, 1)}
assert (MR, MF, MD) == ("0.84", "0.32", "0.56") and LAB == {-1: "0.06", 0: "0.32", 1: "0.13"}
W = "34_7-6"
assert two(raw[W]) == MR and two(res[W]) == MF and res[W] == res.median() and res.idxmax() == "34_7-9" and res.idxmin() == "34_8-3"

# ---------------------------------------------------------------- photographs: central slice of each frame, full width between rulers
PX0, PX1, PYC = 300, 5900, 2000
def strip(w, d, st, lo, hi, wpx, hpx):
    """one bitmap: each bag fills its own depth interval with the central slice of its own photograph, uniform scale, no colour change."""
    tag = Path(os.environ["F4_CACHE"]) / f"strip5_{w}_{wpx}x{hpx}.npy" if os.environ.get("F4_CACHE") else None
    if tag and tag.exists():
        return np.load(tag)
    row = lambda v: int(round((v - lo) / (hi - lo) * hpx))
    def one(k):
        y0, y1 = row(d[k] - st[k]), row(d[k]); h = (PX1 - PX0) * (y1 - y0) / wpx
        im = Image.open(T9 / f"Wells/{w}/DRILLING/{w}_CUTTINGS_PHOTO_M_{round(d[k] * 100)}_W_1.JPG"); assert im.size == (6000, 4000)
        im.draft("RGB", (3000, 2000)); im = im.convert("RGB"); f = im.width / 6000
        return y0, np.asarray(im.resize((wpx, y1 - y0), Image.LANCZOS, box=[v * f for v in (PX0, PYC - h / 2, PX1, PYC + h / 2)]))
    out = np.full((hpx, wpx, 3), 255, np.uint8)
    with ThreadPoolExecutor(8) as ex:
        for y0, a in ex.map(one, range(len(d))):
            out[y0:y0 + len(a)] = a
    if tag: np.save(tag, out)
    return out

def tops(w):
    f = [p for p in (T9 / f"Wells/{w}").iterdir() if "formation" in p.name.lower() and "tops" in p.name.lower() and not p.name.startswith(".")]
    out = {}
    for line in f[0].read_text().splitlines()[1:]:
        q = line.split("\t")
        if len(q) >= 2:
            n, z = (q[1], q[2]) if len(q) == 3 else (q[1], q[0])
            out.setdefault(n.strip(), float(z))
    return out

# ---------------------------------------------------------------- layout (mm)
W_, H_ = 170, 92
fig = figure(W_, H_)
ft = lambda x, y, s, **k: fig.text(x / W_, y / H_, s, **{"fontsize": 7, "ha": "left", "va": "baseline", **k})
def ln(x0, x1, y, **k): fig.add_artist(plt.Line2D([x0 / W_, x1 / W_], [y / H_] * 2, solid_capstyle="butt", **k))
num = lambda v, p=None: f"{v:g}".replace("-", "−")
DARK, PALEM, PALEP = "#4F5860", "#C9CED3", "#F7CFB2"
BY, TH = 13.4, 64.4
UX, UW, SW, TW = 11.0, 20.6, 9.0, 29.5
SX = UX + UW + 0.8; RX = SX + SW + 1.2; EX = RX + TW + 2.2

# ---------------------------------------------------------------- (a) 34/7-6
letter(fig, 1, H_ - 0.8, "(a)"); msg(fig, 6.8, H_ - 3.6, "34/7-6: most of the match is depth trend")
g = P[P.well == W].sort_values("depth_m"); d = g.depth_m.values; n = len(g); assert n == 82
lo, hi = d.min() - 12, d.max() + 4
mk = lambda x, ww: axes(fig, x, BY, ww, TH)
u = mk(UX, UW); u.set_xlim(0, 1); T = tops(W)
U = [("Nordland Group", T["NORDLAND GP"], T["UTSIRA FM"]), ("Utsira Formation", T["UTSIRA FM"], T["HORDALAND GP"]), ("Hordaland Group", T["HORDALAND GP"], T["ROGALAND GP"]), ("Rogaland Group", T["ROGALAND GP"], T["SHETLAND GP"])]
for k, (nm, a, b) in enumerate(U):
    a, b = max(a, lo), min(b, hi)
    u.axhspan(a, b, fc=("#EEF0F2", "#D3D8DC")[k % 2], ec="none"); u.text(0.5, (a + b) / 2, nm, fontsize=7, ha="center", va="center_baseline")
u.set_xticks([]); u.set_yticks([t for t in range(1000, 1900, 200)]); u.set_ylabel("Depth (m)", labelpad=1.2)
s = mk(SX, SW); st = np.minimum(np.diff(np.r_[d[0] - 10, d]), 10.0)
WPX, HPX = round(SW / 25.4 * 1200), round(TH / 25.4 * 1200)
s.imshow(strip(W, d, st, lo, hi, WPX, HPX), extent=(0, 1, hi, lo), aspect="auto", interpolation="none")
s.set_xlim(0, 1); s.set_xticks([]); s.set_yticks([])
MAG = 2.5                                              # right track: the same axis, stretched 2.5 times about zero
RXL = (-2.0, 3.0); EXL = tuple(v * (RXL[1] - RXL[0]) / MAG / 2 for v in (-1, 1))
off = [(z, v) for z, v in zip(d, g.rp) if abs(v) > EXL[1]]; assert len(off) == 1 and abs(g.rm).max() < EXL[1], (off, EXL)
assert min(g.T1.min(), g.pred_RD.min()) > RXL[0] and max(g.T1.max(), g.pred_RD.max()) < RXL[1]
for x, A, B, xl in ((RX, g.T1, g.pred_RD, RXL), (EX, g.rm, g.rp, EXL)):
    ax = mk(x, TW); A, B = A.values, B.values
    if x == RX:                                        # the two depth trends (running medians), removed in the right track
        ax.plot(g.tm, d, color=PALEM, lw=4.2, zorder=1, solid_capstyle="butt"); ax.plot(g.tp, d, color=PALEP, lw=4.2, zorder=1.1, solid_capstyle="butt")
    else:
        ax.axvline(0, color=PALEM, lw=2.2, zorder=1)
    ax.plot(B, d, color=PHOTO, lw=1.4, solid_joinstyle="round", zorder=2); ax.plot(A, d, color=XRF, lw=0.7, solid_joinstyle="round", zorder=3)
    ax.set_xlim(*xl); ax.set_xticks([]); ax.set_yticks([])
    (r := ax) if x == RX else (e := ax)
e.plot(EXL[1] + 0.055, off[0][0], marker=">", ms=3.2, mfc=PHOTO, mec="none", clip_on=False, zorder=5)      # one bag off scale
for ax in (u, s, r, e):
    ax.set_ylim(hi, lo)
    for q in ax.spines.values(): q.set_visible(True); q.set_linewidth(0.5)
for x, t, v in ((RX, "as measured", raw[W]), (EX, "±50 m trend removed", res[W])):
    ft(x + TW / 2, BY + TH + 5.4, t, ha="center", fontsize=7.5)
    ft(x + TW / 2 + 4.4, BY + TH + 1.3, "agreement ", ha="right"); ft(x + TW / 2 + 4.6, BY + TH + 1.3, two(v), fontsize=9, fontweight="bold", color=PTEXT)
    ft(x, BY - 3.4, "low"); ft(x + TW, BY - 3.4, "high", ha="right")
    fig.add_artist(matplotlib.patches.FancyArrowPatch(((x + 5.2) / W_, (BY - 2.5) / H_), ((x + TW - 6.2) / W_, (BY - 2.5) / H_), transform=fig.transFigure, arrowstyle="-|>", mutation_scale=5, lw=0.5, color="#111111", shrinkA=0, shrinkB=0))
ft(RX + TW / 2, BY - 7.2, "Si/Al relative to the well", ha="center")
ft(EX + TW / 2, BY - 7.2, "Si/Al relative to the trend", ha="center"); ft(EX + TW / 2, BY - 10.4, "(stretched 2.5 times)", ha="center", color=DARK)
# key in the empty part of the left track
KX, KY = RX + 15.0, BY + 33.0
for k, (t, kws, c) in enumerate((("measured", [(0, dict(color=XRF, lw=0.9))], XRF), ("network", [(0, dict(color=PHOTO, lw=1.6))], PTEXT),
                                 ("±50 m trends", [(0.62, dict(color=PALEM, lw=3.2)), (-0.62, dict(color=PALEP, lw=3.2))], DARK))):
    y = KY - 3.6 * k
    for dy, kw in kws: ln(KX - 3.6, KX - 0.8, y + 0.9 + dy, **kw)
    ft(KX, y, t, color=c)
ft(SX + SW / 2, BY + TH + 1.3, "the bags", ha="center")
mm10 = 10 * 140 * SW / (PX1 - PX0)                       # 10 mm of rock on the page
ln(SX + SW / 2 - mm10 / 2, SX + SW / 2 + mm10 / 2, BY - 1.5, color="#111111", lw=1.2); ft(SX + SW / 2, BY - 4.6, "10 mm", ha="center")

# ---------------------------------------------------------------- (b) eleven wells
BX, BW = 117.5, 51.5
letter(fig, 106.5, H_ - 0.8, "(b)"); msg(fig, 112.3, H_ - 3.6, "In eleven wells 0.84 becomes 0.32")
a = axes(fig, BX, 46.5, BW, 38.5); a.set_xlim(0, BW); a.set_ylim(-0.03, 0.95); XA, XB = 18.5, 37.5
for w in res.sort_values(ascending=False).index:
    hi_ = w in ("34_7-9", "34_8-3")
    a.plot([XA, XB], [raw[w], res[w]], color=PHOTO if hi_ else "#EDBE9C", lw=1.0 if hi_ else 0.7, zorder=3 if hi_ else 2)
    a.plot([XA, XB], [raw[w], res[w]], ls="none", marker="o", ms=3.4, mfc=PHOTO if hi_ else "#EDBE9C", mec="white", mew=0.35, zorder=4 if hi_ else 3)
a.plot([XA, XB], [raw.median(), res.median()], color=PTEXT, lw=2.2, zorder=5); a.plot([XA, XB], [raw.median(), res.median()], ls="none", marker="o", ms=5.6, mfc=PTEXT, mec="white", mew=0.5, zorder=6)
a.text(XA - 2.4, raw.median(), MR, fontsize=9, fontweight="bold", color=PTEXT, ha="right", va="center_baseline")
a.text(XB + 2.4, res.median(), MF, fontsize=9, fontweight="bold", color=PTEXT, ha="left", va="center_baseline")
a.text(XB + 2.4, res.median() - 0.072, "median", fontsize=7, color=PTEXT, ha="left", va="center_baseline")
for w in ("34_7-9", "34_8-3"):
    a.text(XB + 2.4, res[w], name(w), fontsize=7, color=PTEXT, va="center_baseline")
a.plot([XA - 2.0, XA + 2.0], [dep.median()] * 2, color=REF, lw=2.0, solid_capstyle="butt", zorder=7)
a.text(XA - 3.0, dep.median(), f"depth\nalone {MD}", fontsize=7, color=DARK, ha="right", va="center", linespacing=1.0)
a.set_xticks([XA, XB]); a.set_xticklabels(["as measured", "trend removed"], fontsize=7.5); a.tick_params(axis="x", length=0, pad=3)
a.set_yticks([0, 0.2, 0.4, 0.6, 0.8]); a.yaxis.set_major_formatter(num); a.set_ylabel("Agreement (0 none, 1 perfect)"); a.spines["bottom"].set_visible(False)

# ---------------------------------------------------------------- (c) neighbours
letter(fig, 106.5, 38.6, "(c)"); msg(fig, 112.3, 35.8, "The right bag fits best")
a = axes(fig, BX, 10.4, BW, 22.5); a.axhline(0, color=REF, lw=0.4, zorder=0)
a.plot(LAG, null, color=REF, lw=1.0, ls=(0, (3, 2)), zorder=2); a.plot(LAG, obs, color=PHOTO, lw=1.0, zorder=3); a.plot(LAG, obs, ls="none", marker="o", ms=4.0, mfc=PHOTO, mec="white", mew=0.35, zorder=4)
a.set_xticks(LAG); a.set_xticklabels([str(abs(m)) if m else "0" for m in LAG]); a.set_xlim(-5.4, 5.4); a.set_ylim(-0.16, 0.39); a.set_yticks([0, 0.2]); a.yaxis.set_major_formatter(num)
a.set_ylabel("Agreement")
for m, ha, dx, dy in ((-1, "right", 0.08, 0.066), (1, "left", 0.3, 0.03)):
    a.text(m + dx, obs[m + 5] + dy, LAB[m], fontsize=7, color=PTEXT, ha=ha, va="center_baseline")
a.text(0.4, obs[5], LAB[0], fontsize=9, fontweight="bold", color=PTEXT, va="center_baseline")
a.text(-5.3, 0.30, "dashed: expected if\nneighbouring bags\nare merely alike", fontsize=7, color=DARK, va="center", linespacing=1.05)
for x, t, ha in ((-3.3, "bags above", "center"), (0, "same bag", "center"), (3.3, "bags below", "center")):
    ft(BX + BW * (x + 5.4) / 10.8, 4.0, t, ha=ha)
save4(fig, "Fig_remove_the_trend", tiff=True, eps=False)
