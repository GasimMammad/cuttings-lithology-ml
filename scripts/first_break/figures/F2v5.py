"""F2 (v5) same gamma ray, opposite bag. (a) 34/7-6, 1140-1450 m: wireline gamma ray, Si/Al of the bags, one real slice per bag (natural size).
(b) 1250 m, 34/7-6 and (c) 1400 m, 24/9-3: the decisive pair, one size, one scale (x2), frame centre; two smaller frames of 34/7-6 at the same scale.
(d) 24/9-3, 1340-1440 m, same depth scale, same gamma-ray rule, log Si/Al. No colour change to any photograph. Every printed number is asserted."""
import lasio
from matplotlib.patches import Rectangle
from style5 import *

W6, W3 = T9 / "Wells/34_7-6", T9 / "Wells/24_9-3"
D6, D3 = (1140, 1450), (1340, 1440)
PX, CX, CY = 140.0, 3000, 2000               # photographs: 140 px per mm; every crop centred on the frame
MAG = 2.0                                    # enlargement of the large photographs
EDGE, SHALEC = "#111111", "#C9C6BD"


# ---------------------------------------------------------------- data
def gr(path):
    g = lasio.read(str(path), engine="normal").df()["GR"]
    return g[g > 0]


def sial(w, well):
    d = lasio.read(str(w / f"DRILLING/{well}_CUTTINGS_XRF_1.LAS"), engine="normal").df()
    d.index = np.round(d.index.values.astype(float), 1)
    return d


def sands(g, lo, hi, minthick=10):
    """Runs with the 9-sample running median of gamma ray below 25 API."""
    s = g[(g.index >= lo) & (g.index <= hi)]
    low, z, out, st = (s.rolling(9, center=True, min_periods=1).median() < 25).values, s.index.values, [], None
    for i, v in enumerate(low):
        if v and st is None:
            st = z[i]
        if st is not None and (not v or i == len(z) - 1):
            e = z[i] if v else z[i - 1]
            if e - st >= minthick:
                out.append((float(st), float(e)))
            st = None
    return out


g6 = gr(W6 / "34_7-6_DIFL_AC_GR__COMPOSITED.LAS")
g3 = gr(W3 / "LOGS/24_9-3_HQLD_C_2C1__69-1__24-9-3__ISF-LSS-GR__COMPOSITED__1.LAS")
x6, x3 = sial(W6, "34_7-6"), sial(W3, "24_9-3")
r6, r3 = x6.SI / x6.AL, x3.SI / x3.AL
S6, S3 = sands(g6, *D6), sands(g3, *D3)
B6, B3 = list(range(D6[0] + 10, D6[1] + 1, 10)), list(range(D3[0] + 10, D3[1] + 1, 10))
gm = lambda g, d: g[(g.index >= d - 10) & (g.index <= d)].median()
md = lambda a, b: r6[(r6.index >= a) & (r6.index <= b)].median()
print("sands", S6, S3, "| 24/9-3 Si/Al", r3.loc[1320:1450].round(1).to_dict(), "| 34/7-6 between sands", r6.loc[1280:1370].round(2).to_dict())
assert len(S6) == 2 and len(S3) == 1 and len(B6) == 31 and len(B3) == 10
assert [round(b - t) for t, b in S6] == [64, 51] and round(S3[0][1] - S3[0][0]) == 45
assert [f"{gm(g6, d):.0f}" for d in (1200, 1250, 1390)] == ["37", "18", "18"] and f"{gm(g3, 1400):.0f}" == "16"
assert [f"{r6[d]:.1f}" for d in (1200, 1250, 1390)] == ["5.8", "4.2", "3.0"] and f"{r3[1400]:.0f}" == "61"
MED = [((1140, 1200), (1140, 1200), "5.8"), ((1230, 1270), (1240, 1270), "4.3"), ((1280, 1340), (1290, 1340), "3.3"), ((1380, 1400), (1390, 1400), "3.2")]
assert all(f"{md(*q):.1f}" == s for _, q, s in MED)
for d, (t, b) in ((1250, S6[0]), (1390, S6[1]), (1400, S3[0])):
    assert t <= d - 10 and d <= b            # stated interval wholly inside the sand


# ---------------------------------------------------------------- photographs
def crop(w, well, d, wmm, hmm, mag=1.0):
    """wmm x hmm on paper at magnification mag, frame centre, resampled to 600 dpi."""
    pw, ph = wmm / mag * PX, hmm / mag * PX
    im = Image.open(w / f"DRILLING/{well}_CUTTINGS_PHOTO_M_{d * 100}_W_1.JPG").convert("RGB")
    assert im.size == (6000, 4000) and 260 <= CX - pw / 2 and CX + pw / 2 <= 5980 and 260 <= CY - ph / 2 and CY + ph / 2 <= 3560
    box = (round(CX - pw / 2), round(CY - ph / 2), round(CX + pw / 2), round(CY + ph / 2))
    return np.asarray(im.crop(box).resize((round(wmm / 25.4 * 600), round(hmm / 25.4 * 600)), Image.LANCZOS))


# ---------------------------------------------------------------- layout (mm)
WF, HF = 170, 100
fig = figure(WF, HF)
bg = axes(fig, 0, 0, WF, HF, zorder=-5); bg.set_xlim(0, WF); bg.set_ylim(0, HF); bg.axis("off")
fg = axes(fig, 0, 0, WF, HF, zorder=20); fg.set_xlim(0, WF); fg.set_ylim(0, HF); fg.axis("off"); fg.patch.set_visible(False)
YT, YB = 84.2, 2.4
K = (YT - YB) / (D6[1] - D6[0])              # mm per metre, both wells
y6 = lambda d: YT - (d - D6[0]) * K
YB3 = YB; YT3 = YB3 + (D3[1] - D3[0]) * K
y3 = lambda d: YT3 - (d - D3[0]) * K
GX, GW, SX, SW, PX0, PW = 10.5, 16.2, 28.2, 15.6, 45.3, 12.2              # (a): gamma ray, Si/Al, strip
BX, CX0, BW, BH, HEAD = 64.6, 119.0, 50.0, 43.6, 4.5                      # the pair
BY = 95.0 - 0.9 - HEAD - BH
G3X, G3W, S3X, S3W, P3X, P3W = 126.2, 12.2, 139.8, 13.8, 155.0, 8.0       # (d)


def head(xc, y, t):
    fig.text(xc / WF, (y + 4.6) / HF, t, fontsize=7.5, ha="center", va="bottom", linespacing=1.1)


def track(x, w, yb, yt, D, lab, xlim, xt, yl=None, log=False):
    a = axes(fig, x, yb, w, yt - yb)
    a.patch.set_visible(False); a.set_ylim(D[1], D[0])
    if log:
        a.set_xscale("log"); a.minorticks_off()
    a.set_xlim(*xlim); a.set_xticks(xt); a.set_xticklabels([str(v) for v in xt]); a.xaxis.tick_top(); head(x + w / 2, yt, lab)
    for s in a.spines.values():
        s.set_visible(True); s.set_linewidth(0.5)
    a.set_yticks(yl or []); a.tick_params(width=0.5)
    return a


def gamma(x, w, yb, yt, g, D, S, yl):
    a = track(x, w, yb, yt, D, "gamma ray\n(API)", (0, 60), [0, 25, 50], yl)
    a.axvline(25, color=REF, lw=0.6, ls=(0, (3, 2)), zorder=1)
    q = g[(g.index >= D[0]) & (g.index <= D[1])]
    a.plot(q.values, q.index.values, color=XRF, lw=0.7, zorder=3)
    for t, b in S:
        a.text(43, (t + b) / 2, f"sand\n{b - t:.0f} m", fontsize=7, ha="center", va="center", linespacing=1.1)
    return a


def strip(x, w, w_, well, bags, y):
    """Photographic log: one slice per bag over its stated 10 m, natural size."""
    for d in bags:
        p = axes(fig, x, y(d), w, 10 * K)
        p.imshow(crop(w_, well, d, w, 10 * K), extent=(0, 1, 0, 1), aspect="auto", interpolation="none"); p.axis("off")
    for d in bags[:-1]:
        fg.plot([x, x + w], [y(d)] * 2, color="white", lw=0.35, solid_capstyle="butt")


def tag(x, w, y, d, bold=False):
    """Frame one slice of a strip and print its depth beside it."""
    fg.add_patch(Rectangle((x, y(d)), w, 10 * K, fc="none", ec=EDGE, lw=0.9))
    fg.text(x + w + 0.7, y(d) + 5 * K, f"{d}", fontsize=7, fontweight="bold" if bold else "normal", ha="left", va="center")


def big(x, y, w, h, hd, w_, well, d, lines, sand, bar=False):
    """Enlarged photograph, frame centre, with a header bar; header fill = what the log says."""
    p = axes(fig, x, y, w, h)
    p.imshow(crop(w_, well, d, w, h, MAG), extent=(0, w, 0, h), interpolation="none"); p.set_xticks([]); p.set_yticks([])
    for s in p.spines.values():
        s.set_visible(True); s.set_linewidth(0.5); s.set_color(EDGE)
    fg.add_patch(Rectangle((x, y + h), w, hd, fc=SANDC if sand else SHALEC, ec=EDGE, lw=0.5))
    n = len(lines)
    for i, (t, b) in enumerate(lines):
        fg.text(x + 1.1, y + h + hd * (n - i - 0.5) / n - 0.1 + (0.1 if n > 1 else 0), t, fontsize=7.5 if b else 7, fontweight="bold" if b else "normal", va="center", ha="left")
    if bar:
        L = 5 * MAG
        fg.add_patch(Rectangle((x + w - L - 2.6, y), L + 2.6, 5.0, fc="white", ec="none"))
        fg.plot([x + w - L - 1.3, x + w - 1.3], [y + 1.1] * 2, color="black", lw=1.6, solid_capstyle="butt")
        fg.text(x + w - 1.3 - L / 2, y + 1.6, "5 mm", fontsize=7, ha="center", va="bottom")


# sand bands run behind every track of the well
for t, b in S6:
    bg.add_patch(Rectangle((GX, y6(b)), PX0 + PW + 0.6 - GX, (b - t) * K, fc=SANDC, ec="none"))
for t, b in S3:
    bg.add_patch(Rectangle((G3X, y3(b)), P3X + P3W + 0.6 - G3X, (b - t) * K, fc=SANDC, ec="none"))

# ---------------------------------------------------------------- (a) 34/7-6
a = gamma(GX, GW, YB, YT, g6, D6, S6, range(1150, 1451, 50))
a.set_ylabel("Depth (m)", labelpad=1.5)
a.text(20.3, 1177, "25 API cut-off", fontsize=7, color=REF, rotation=90, ha="center", va="center")
b = track(SX, SW, YB, YT, D6, "Si/Al\nof the bag", (2, 7), [3, 4, 5, 6])
v = np.array([r6[d] for d in B6])
b.stairs(v, np.array([B6[0] - 10] + B6), orientation="horizontal", baseline=None, color=XRF, lw=0.8)
for ((t, e), bags, s), dx in zip(MED, (-1.05, 1.25, 1.25, 1.25)):
    m = md(*bags)
    b.plot([m, m], [t, e], color=MID, lw=2.6, solid_capstyle="butt", zorder=0.5)
    b.text(m + dx, (t + e) / 2 + (13 if dx < 0 else 0), s, fontsize=9, fontweight="bold", ha="center", va="center")
b.text(3.65, 1161.5, "median\nof these\nbags", fontsize=7, ha="center", va="center", linespacing=1.05)
strip(PX0, PW, W6, "34_7-6", B6, y6)
head(PX0 + PW / 2, YT, "the bags,\nnatural size")
for d in (1200, 1250, 1390):
    tag(PX0, PW, y6, d, bold=d == 1250)

# ---------------------------------------------------------------- (b) (c) the pair
big(BX, BY, BW, BH, HEAD, W6, "34_7-6", 1250, [(f"34/7-6, 1250 m: {gm(g6, 1250):.0f} API, Si/Al {r6[1250]:.1f}", True)], True, bar=True)
big(CX0, BY, BW, BH, HEAD, W3, "24_9-3", 1400, [(f"24/9-3, 1400 m: {gm(g3, 1400):.0f} API, Si/Al about 60", True)], True, bar=True)
# two smaller frames of 34/7-6
GAP = 1.6; W2 = (BW - GAP) / 2; H2 = 7.2; TOP2 = BY - 2.6; P2 = TOP2 - H2 - YB
for x, d, t, s in ((BX, 1200, "1200 m, shale", False), (BX + W2 + GAP, 1390, "1390 m, sand", True)):
    big(x, YB, W2, P2, H2, W6, "34_7-6", d, [(t, True), (f"{gm(g6, d):.0f} API, Si/Al {r6[d]:.1f}", False)], s)

# ---------------------------------------------------------------- (d) 24/9-3
gamma(G3X, G3W, YB3, YT3, g3, D3, S3, [1350, 1400])
c = track(S3X, S3W, YB3, YT3, D3, "Si/Al\n(log scale)", (2, 100), [3, 10, 30], log=True)
c.stairs(np.array([r3[d] for d in B3]), np.array([B3[0] - 10] + B3), orientation="horizontal", baseline=None, color=XRF, lw=0.8)
strip(P3X, P3W, W3, "24_9-3", B3, y3); head(P3X + P3W / 2, YT3, "the\nbags")
tag(P3X, P3W, y3, 1400, bold=True)

for x, y, l, t in ((1, 98.6, "(a)", "34/7-6: two sands absent from the bags"), (BX, 98.6, "(b)", "Log: sand. Bag: claystone"), (CX0, 98.6, "(c)", "Log: sand. Bag: loose quartz"),
                   (CX0, YT3 + 15.4, "(d)", "24/9-3: quartz below the sand too")):
    letter(fig, x, y, l); msg(fig, x + 5.4, y - 2.7, t)
print(f"scale {K:.4f} mm/m; BY {BY:.1f}; small {W2:.1f} x {P2:.1f}; YT3 {YT3:.1f}; large x{MAG}")
save4(fig, "Fig_same_gamma_ray", tiff=True, eps=False)
