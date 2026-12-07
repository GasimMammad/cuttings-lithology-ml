"""F9 (v7): two new wells, scored blind. (a) Tertiary, agreement with local Si/Al (v11 frozen models; bars, eleven-well medians).
(b) Below the base Cretaceous, agreement with the sand fraction transcribed from the mud log (v12; bars, six-well exploratory medians).
(c) The two series below the base Cretaceous, trend removed, kept stretches only. (d) Each well's two bags at most 50 m apart that the frozen
model separates most (rule of Figure 6). Values from data/F9_values.json, F9_bags.csv, F9_pairs.csv (F9_data.py; asserted there). Photos unretouched."""
import json
import pandas as pd
from matplotlib.patches import FancyBboxPatch, Rectangle
import matplotlib.patheffects as pe
from scipy.stats import spearmanr
from style5 import *

V = json.load(open(DATA / "F9_values.json")); B = pd.read_csv(DATA / "F9_bags.csv"); PR = pd.read_csv(DATA / "F9_pairs.csv")
WELLS = ["34_8-1", "34_8-4_S"]
BB = {w: json.load(open(Path.home() / "sinkite_ml_work_v2/v12/posthoc/posthoc_v12.json"))[w]["block_bootstrap_rho_95"] for w in WELLS}
assert [f"{x:.2f}" for w in WELLS for x in BB[w]] == ["0.23", "0.54", "0.28", "0.55"]
assert [int((B.well.eq(w) & B.keep).sum()) for w in WELLS] == [221, 271]
def two(v):
    s = f"{np.floor(abs(v) * 100 + 0.5) / 100:.2f}"
    return s if (v >= 0 or s == "0.00") else "−" + s
W, H = 170, 115
fig = figure(W, H)
txt = lambda x, y, s, **k: fig.text(x / W, y / H, s, **{"fontsize": 7, "ha": "left", "va": "center", "color": "#111111", **k})


def dots(x0, y0, w, h, rows, old, letter_, title, nb=None, sep=None):
    letter(fig, x0 - 33.0, y0 + h + 7.4, letter_); msg(fig, x0 - 27.0, y0 + h + 4.6, title)
    a = axes(fig, x0, y0, w, h); a.set_xlim(-0.12, 0.62); a.set_ylim(len(rows) - 0.4, -0.6)
    a.axvline(0, color=REF, lw=0.6, ls=(0, (4, 3)), zorder=1)
    for r, (key, lab, mk, c, tc) in enumerate(rows):
        v = V[old[0]][key]
        if key in V["old"][old[0]]:
            o = V["old"][old[0]][key]; a.plot([o, o], [r - 0.30, r + 0.30], color="#AEB4BA", lw=2.4, solid_capstyle="butt", zorder=2)
        if old[0] == "sand_below_BCU" and key == "network":          # 95% moving-block bootstrap within each well (v12 post hoc)
            for k_, (w_, dy) in enumerate((("34_8-1", -0.27), ("34_8-4_S", 0.27))):
                lo_, hi_ = BB[w_]; a.plot([lo_, hi_], [r + dy] * 2, color=c, lw=0.9, solid_capstyle="butt", zorder=3)
                a.plot([lo_, lo_, None, hi_, hi_], [r + dy - 0.08, r + dy + 0.08, None, r + dy - 0.08, r + dy + 0.08], color=c, lw=0.9, zorder=3)
        a.plot(v[0], r, ls="", marker=mk, ms=5.6, mfc=c, mec="white", mew=0.6, zorder=4)
        a.plot(v[1], r, ls="", marker=mk, ms=5.6, mfc="white", mec=c, mew=1.1, zorder=4)
        yr = y0 + h * (1 - (r + 0.6) / (len(rows) + 0.2))
        txt(x0 - 1.6, yr, lab, ha="right", fontsize=7.5, color=tc)
        txt(x0 + w + 1.4, yr, two(v[0]), fontsize=8.5, fontweight="bold", color=tc)
        txt(x0 + w + 9.4, yr, two(v[1]), fontsize=8.5, color=tc)
    a.spines["left"].set_visible(False); a.set_yticks([]); a.set_xticks([0, 0.2, 0.4, 0.6]); a.set_xticklabels(["0", "0.2", "0.4", ""])
    a.set_xlabel("agreement (0 none, 1 perfect)", labelpad=1.5)
    txt(x0 + w + 1.4, y0 + h + 1.6, "8-1", fontsize=7, color=REF); txt(x0 + w + 9.4, y0 + h + 1.6, "8-4 S", fontsize=7, color=REF)
    txt(x0 + w + 1.4, y0 - 3.0, str(nb[0]), fontsize=7, color=REF); txt(x0 + w + 9.4, y0 - 3.0, f"{nb[1]} bags", fontsize=7, color=REF)
    if sep is not None:
        ys = y0 + h * (1 - (sep + 0.6) / (len(rows) + 0.2))
        fig.add_artist(matplotlib.lines.Line2D([(x0 - 27.0) / W, (x0 + w + 18.0) / W], [ys / H] * 2, color=REF, lw=0.5, ls=(0, (2, 2))))
    return a


# ---------------- (a) Tertiary Si/Al, v11
YT, HT = 80.0, 25.0
dots(33.5, YT, 38, HT, [("network", "network", "o", PHOTO, PTEXT), ("bright-pixel share", "bright-pixel share", "^", COLOUR, COLOUR),
                        ("colour and texture", "colour and texture", "D", COLOUR, COLOUR), ("mean colour", "mean colour", "D", "#7FB2D6", COLOUR)],
     ("tertiary_SiAl",), "(a)", "Tertiary, Si/Al: the network holds, mean colour fails", nb=(177, 116))
# ---------------- (b) sand fraction below the base Cretaceous, v12
dots(120.5, YT, 27, HT, [("network", "network", "o", PHOTO, PTEXT), ("measured Si/Al", "measured Si/Al", "s", XRF, XRF),
                         ("colour and texture", "colour and texture", "D", COLOUR, COLOUR), ("network, Si/Al held fixed", "network, Si/Al\nheld fixed†", "o", "#E9A77A", PTEXT)],
     ("sand_below_BCU",), "(b)", "Below base Cretaceous: sand on the mud log", nb=(221, 271), sep=2.5)
# legend line under (a) and (b)
yl = YT - 10.4
fig.add_artist(matplotlib.lines.Line2D([2.0 / W], [yl / H], marker="o", ms=4.6, mfc=XRF, mec="white", ls=""))
txt(3.6, yl, "filled: 34/8-1", color=REF)
fig.add_artist(matplotlib.lines.Line2D([22.5 / W], [yl / H], marker="o", ms=4.6, mfc="white", mec=XRF, mew=1.0, ls=""))
txt(24.1, yl, "open: 34/8-4 S", color=REF)
fig.add_artist(Rectangle((45.5 / W, (yl - 1.5) / H), 0.85 / W, 3.0 / H, fc="#AEB4BA", ec="none"))
txt(47.4, yl, "grey bar: old-well median, each held out in turn (eleven in a, six in b); lines: 95% intervals†", color=REF)

# ---------------- (c) depth tracks
YC, HC = 6.5, 52.0
letter(fig, 0.6, YC + HC + 9.0, "(c)"); msg(fig, 6.6, YC + HC + 6.2, "Bag by bag, below base Cretaceous")
NOFF = []
for k, w in enumerate(WELLS):
    g = B[(B.well == w) & B.keep].sort_values("depth_m")
    x0 = 13.0 + k * 37.0; a = axes(fig, x0, YC, 26.0, HC)
    for s, gs in g.groupby("stretch"):
        a.plot(gs.hp_sand / g.hp_sand.std(), gs.depth_m, color=XRF, lw=0.6, zorder=2)
        a.plot(gs.hp_s4 / g.hp_s4.std(), gs.depth_m, color=PHOTO, lw=0.8, zorder=3)
        for col_, c_ in (("hp_sand", XRF), ("hp_s4", PHOTO)):           # values beyond the axis: arrow at the edge
            v_ = gs[col_] / g[col_].std(); off = v_.abs() > 4.2
            for vv, dd in zip(v_[off], gs.depth_m[off]):
                a.plot(np.sign(vv) * 3.95, dd, marker=">" if vv > 0 else "<", ms=3.2, mfc=c_, mec="none", ls="", zorder=5, clip_on=False); NOFF.append((w, round(dd), round(float(vv), 1)))
    a.set_ylim(g.depth_m.max() + 10, g.depth_m.min() - 10); a.set_xlim(-4.2, 4.2); a.set_xticks([])
    a.axvline(0, color=REF, lw=0.4, zorder=1)
    a.set_yticks(range(int(np.ceil(g.depth_m.min() / 200) * 200), int(g.depth_m.max()) + 1, 200))
    if k == 0:
        a.set_ylabel("Depth (m)", labelpad=1.0)
    rho = V["sand_below_BCU"]["network"][k]
    txt(x0 + 13.0, YC + HC + 2.2, f"{name(w)}", ha="center", fontsize=7.5, fontweight="bold")
    txt(x0 + 13.0, YC - 2.4, f"agreement {two(rho)}", ha="center", fontsize=7.5, color=PTEXT)
txt(76.0, YC + HC - 1.0, "logged sand", color=XRF, fontsize=7.5, ha="left")
txt(76.0, YC + HC - 4.4, "network", color=PTEXT, fontsize=7.5, ha="left")
txt(76.0, YC + HC - 8.8, "trend removed,\neach scaled by\nits spread;\ngaps: casing\nshoes, cores;\narrow: off scale;\ndepth scales\ndiffer", color=REF, fontsize=7, ha="left", va="top", linespacing=1.1)

# ---------------- (d) photographs, rule-chosen pairs
TW = 17.0; MAG = 1.5; X0 = 105.0
letter(fig, 92.0, YC + HC + 9.0, "(d)"); msg(fig, 98.0, YC + HC + 6.2, "The boldest call in each well")
n = int(round(TW / MAG * 140))
yP1, yP2 = YC + HC - 5.0 - TW, YC + HC - 5.0 - 2 * TW - 9.0
txt(X0 - 2.2, yP1 + TW / 2, "called sandier", ha="center", fontsize=7.5, color=PTEXT, fontweight="bold", rotation=90)
txt(X0 - 2.2, yP2 + TW / 2, "called less sandy", ha="center", fontsize=7.5, color=PTEXT, fontweight="bold", rotation=90)
for k, p in enumerate(PR.itertuples()):
    x = X0 + k * (TW + 15.5); xc = x + TW / 2
    txt(xc, YC + HC + 2.2, name(p.well), ha="center", fontsize=7.5, fontweight="bold")
    for path, q, sd, yp in ((p.path_hi, p.hi, p.sand_hi, yP1), (p.path_lo, p.lo, p.sand_lo, yP2)):
        im = Image.open(path).convert("RGB"); assert im.size == (6000, 4000)
        c = im.crop((3000 - n // 2, 2000 - n // 2, 3000 + n // 2, 2000 + n // 2)).resize((int(TW / 25.4 * 600),) * 2, Image.LANCZOS)
        a = axes(fig, x, yp, TW, TW); a.imshow(np.asarray(c), aspect="auto", interpolation="none"); a.axis("off")
        txt(x + TW + 1.0, yp + TW - 2.0, f"{q:.0f} m", fontsize=7, color=REF)
        txt(x + TW + 1.0, yp + TW - 5.6, "logged", fontsize=7, color=REF)
        txt(x + TW + 1.0, yp + TW - 9.0, f"{100 * sd:.0f}% sand", fontsize=7.5, fontweight="bold")
    v = "right" if p.verdict == "right" else "log: equal"
    txt(xc, yP2 - 3.2, v, ha="center", fontsize=7.5, fontweight="bold" if p.verdict == "right" else "normal")
L = 3 * MAG
fig.add_artist(Rectangle(((X0 + TW - L - 1.2) / W, (yP2 + 0.9) / H), L / W, 0.75 / H, fc="white", ec="#111111", lw=0.4, zorder=10))
txt(X0 + TW - 1.2 - L / 2, yP2 + 2.95, "3 mm", ha="center", color="white", zorder=11, path_effects=[pe.withStroke(linewidth=1.4, foreground="#111111")])
assert list(PR.verdict) == ["right", "tie"]
print("off scale", NOFF)
save4(fig, "Fig_two_new_wells", tiff=True, eps=False)
