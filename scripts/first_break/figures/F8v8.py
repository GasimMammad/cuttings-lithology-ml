"""Figure 8 (v5). (a) 34/7-9: the 1986 mud log redrawn from the digitised blocks, the same bags as photographs, two of them enlarged with the geologist's
remark in plain English; (b) agreement with logged sand; (c) distance from 34 official tops. Data and asserts from F6v4.py; nothing synthetic, no scan."""
import re
src = open(__file__.replace("F8v8.py", "F6v4.py")).read().split("# ---------------------------------------------------------------- the scan")[0].replace("from style4 import *", "from style5 import *")
exec(src)
from style5 import *
from matplotlib.patches import Rectangle, Polygon
def photo(d, w_mm, h_mm, dpi=600, scale=1.0):
    p = Image.open(WELL / f"34_7-9_CUTTINGS_PHOTO_M_{d * 100:06d}_W_1.JPG").convert("RGB"); assert p.size == (6000, 4000)
    a, b = w_mm / scale * 140, h_mm / scale * 140
    return np.asarray(p.crop((int(3000 - a / 2), int(2000 - b / 2), int(3000 + a / 2), int(2000 + b / 2))).resize((int(w_mm / 25.4 * dpi), int(h_mm / 25.4 * dpi)), Image.LANCZOS))
W, H = 170, 101; fig = figure(W, H)
txt = lambda x, y, s, **k: fig.text(x / W, y / H, s, **{"fontsize": 7.2, "ha": "left", "va": "center", **k})
line = lambda x, y, **k: fig.add_artist(plt.Line2D(np.array(x) / W, np.array(y) / H, **k))
# ---- (a)
letter(fig, 0.5, H - 0.3, "(a)"); msg(fig, 6.5, H - 2.9, "What the geologist logged, and what is in the bag")
Y0, HT = 5.0, 80.0; mmm = HT / (D1 - D0); yd = lambda d: Y0 + (D1 - d) * mmm
x1, w1 = 11.0, 20.0
a = axes(fig, x1, Y0, w1, HT); a.set_xlim(0, 100); a.set_ylim(D1, D0); a.set_yticks(range(2910, 2951, 10)); a.set_xticks([]); a.set_ylabel("Depth (m)", labelpad=1)
SH, OT = "#C9C6BD", "#8FA3AD"; kinds = set()
for b in blocks:
    t, u = max(b["top"], D0), min(b["bottom"], D1)
    if u <= t: continue
    s = b.get("sand", 0) + b.get("ssst", 0); c = b.get("clay", 0); o = 100 - s - c; kinds |= {k for k in b if k not in ("top", "bottom", "flag", "unsure", "sand", "clay")}
    a.add_patch(Rectangle((0, t), s, u - t, fc=SANDC, ec="none")); a.add_patch(Rectangle((s, t), c, u - t, fc=SH, ec="none")); a.add_patch(Rectangle((s + c, t), o, u - t, fc=OT, ec="none")) if o > 0 else None
print("other kinds", kinds)
for s_ in a.spines.values(): s_.set_visible(True)
txt(x1, 2.2, "blue-grey: carbonate", fontsize=7, color=REF)
txt(x1 + w1 / 2, Y0 + HT + 7.6, "1986 mud log,", ha="center"); txt(x1 + w1 / 2, Y0 + HT + 4.8, "share of", ha="center"); txt(x1 + w1 * .27, Y0 + HT + 1.8, "sand", ha="center", fontweight="bold", color="#8A6A12"); txt(x1 + w1 * .76, Y0 + HT + 1.8, "claystone", ha="center", fontweight="bold", color="#5d5a52")
x2, w2 = x1 + w1 + 2.2, 27.0
for r in lab.itertuples():
    d = int(r.depth_m); hb = (r.depth_m - r.a) * mmm; p = axes(fig, x2, yd(r.depth_m) + 0.12, w2, hb - 0.24); p.imshow(photo(d, w2, hb - 0.24), aspect="auto", interpolation="none"); p.axis("off")
    if d in (LOWB, HIGHB): fig.add_artist(Rectangle((x2 / W, (yd(r.depth_m)) / H), w2 / W, hb / H, fc="none", ec=BLACK, lw=1.1, transform=fig.transFigure))
txt(x2 + w2 / 2, Y0 + HT + 4.8, "the bags, one per 3 m,", ha="center"); txt(x2 + w2 / 2, Y0 + HT + 1.8, "natural size", ha="center")
x3, w3, h3 = x2 + w2 + 6.0, 40.0, 24.0
TXT = {LOWB: ("2935 m: logged 10% sand", "Claystone, medium to dark red-brown,\nrarely light grey-green; soft to firm, silty,\nfinely micaceous"), HIGHB: ("2950 m: logged 100% sand", "Sand, clear to translucent, locally pale\norange-red; fine to medium, well sorted;\ntraces of mica and kaolin")}
for d, yt in ((LOWB, Y0 + HT - h3), (HIGHB, Y0 + 11.2)):
    p = axes(fig, x3, yt, w3, h3); p.imshow(photo(d, w3, h3, scale=1.6), aspect="auto", interpolation="none"); p.axis("off")
    r = lab[lab.depth_m == d].iloc[0]; ya, yb = yd(r.a), yd(r.depth_m); line([x2 + w2, x3], [ya, yt + h3], color=BLACK, lw=0.6); line([x2 + w2, x3], [yb, yt], color=BLACK, lw=0.6)
    txt(x3, yt + h3 + 1.7, TXT[d][0], fontweight="bold", fontsize=7.8); txt(x3, yt - 1.0, TXT[d][1], va="top", linespacing=1.18, color="#333333")
line([x3 + w3 - 8, x3 + w3], [Y0 + 9.6, Y0 + 9.6], color=BLACK, lw=0) ; 
b5 = axes(fig, x3 + w3 - 11.5, Y0 + 11.9, 10.8, 4.0); b5.set_xlim(0, 10.8); b5.set_ylim(0, 4); b5.axis("off"); b5.add_patch(Rectangle((0, 0), 10.8, 4, fc="white", ec="none")); b5.plot([1.4, 9.4], [0.9, 0.9], color=BLACK, lw=1.6, solid_capstyle="butt"); b5.text(5.4, 1.4, "5 mm", fontsize=7, ha="center", va="bottom")
# disagreement
yy = (yd(2923) + yd(2920)) / 2; y2 = (yd(2932) + yd(2929)) / 2
txt(x3 + 3.0, yd(2926.2), "Here they disagree: the log says\n17% and 20% sand, the bags look sandy", color="#7a2d12", linespacing=1.15, fontsize=7.2) if False else None
for y in (yy, y2): fig.add_artist(Polygon([((x2 - 0.3) / W, y / H), ((x2 - 1.9) / W, (y + 1.0) / H), ((x2 - 1.9) / W, (y - 1.0) / H)], closed=True, fc=BLACK, ec="none", transform=fig.transFigure, zorder=6))
tx = x3 + 2.6; ty = Y0 + HT - h3 - 15.2; fig.add_artist(Polygon([((x3 + 1.6) / W, ty / H), (x3 / W, (ty + 1.0) / H), (x3 / W, (ty - 1.0) / H)], closed=True, fc=BLACK, ec="none", transform=fig.transFigure)); txt(tx, ty, "two bags look sandier than the log", fontsize=7.2)
# ---- (b)
XR0, WR = 113.0, 29.0; letter(fig, XR0 - 2.5, H - 0.3, "(b)"); msg(fig, XR0 + 3.4, H - 2.9, "Follows sand where sand is common")
DD = [("Tertiary, little sand", TER, 79.5), ("Jurassic–Triassic, much sand", JUR, 62.5)]
for t, blk, y in DD:
    txt(XR0, y + 11.6, t, fontweight="bold", fontsize=7.5)
    ax = axes(fig, XR0 + 17.5, y, WR - 2.5, 10.2); ax.set_xlim(-0.14, 0.78); ax.set_ylim(-0.45, 2.0); ax.axvline(0, color=REF, lw=0.6, ls=(0, (3, 2))); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    for j, (k, lab_, st) in enumerate((("photo", "network", dict(marker="o", c=PHOTO)), ("xrf", "measured Si/Al", dict(marker="s", c=XRF)))):
        v = np.array(list(blk[k]["per_well"].values())); yv = 1 - j; sv = np.sort(v); dy = np.zeros(6)
        for q in range(1, 6): dy[q] = dy[q - 1] + 0.30 if sv[q] - sv[q - 1] < 0.035 else 0
        dy = np.array([0.42 + x * 0.6 for x in dy]) if True else dy; ax.plot(sv, yv + dy, ls="", marker=st["marker"], ms=3.0, mfc=st["c"], mec="none", alpha=0.35, zorder=2); ax.plot(blk[k]["median"], yv, ls="", marker=st["marker"], ms=6, mfc=st["c"], mec="white", mew=0.6, zorder=4)
        txt(XR0 + 16.6, y + 10.2 * (yv + 0.45) / 2.45, lab_, ha="right", color=PTEXT if k == "photo" else BLACK); txt(XR0 + 17.5 + WR - 1.0, y + 10.2 * (yv + 0.45) / 2.45, two(blk[k]["median"]), fontsize=9, fontweight="bold", color=PTEXT if k == "photo" else BLACK)
    ax.set_xticks([0, 0.5] if t.startswith("J") else [0, 0.5]); ax.set_xticklabels(["0", "0.5"] if t.startswith("J") else ["", ""])
txt(XR0 + 17.5, 55.2, "small: six wells; large: median; 1 is perfect", fontsize=7, color=REF, ha="left") if False else txt(XR0, 55.0, "small marks, six wells; large, median (34/8-3 and\nits sidetrack held out together); 1 is perfect", fontsize=7, color=REF, linespacing=1.15)
# ---- (c)
letter(fig, XR0 - 2.5, 48.4, "(c)"); msg(fig, XR0 + 3.4, 45.8, "The nearest well is closer overall")
ax = axes(fig, XR0 + 17.5, 14.6, WR - 2.5, 27.0); ax.set_xlim(0, 262); ax.set_ylim(-0.55, 3.55); ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.set_xticks([0, 100, 200]); ax.set_xlabel("miss from official top (m)", labelpad=1)
assert abs(TOP.err_xrf.median() - SJ["reference: measured XRF chemistry, same method"]["median_error_m"]) < 1e-9 and TOP.err_xrf.notna().all()
for j, (col, lab_, c) in enumerate((("err_offset", "nearest well", REF), ("err_regional", "regional\nforecast", REF), ("err_xrf", "measured\nXRF", BLACK), ("err_photo", "network", PHOTO))):
    y = 3 - j; v = TOP[col].values; ax.plot([], []); ax.vlines(v[v <= 262], y - 0.26, y + 0.26, color=c, lw=0.7, alpha=0.75); md = TOP[col].median(); ax.vlines(md, y - 0.40, y + 0.40, color=BLACK, lw=2.0, zorder=4); n = int((v > 262).sum())
    yy = 14.6 + 27.0 * (y + 0.55) / 4.1; txt(XR0 + 16.6, yy, lab_, ha="right", color=PTEXT if col == "err_photo" else BLACK, linespacing=1.0); txt(XR0 + 17.5 + WR - 1.0, yy, f"{half(md):.0f} m", fontsize=9, fontweight="bold", color=PTEXT if col == "err_photo" else BLACK, ha="left"); print(col, md, "beyond 262:", n)
txt(XR0, 4.4, "ticks, 34 formation tops; bar, median; misses\nbeyond 262 m not drawn (2, 5, 7 and 4)", fontsize=7, color=REF, linespacing=1.15)
print("xrf median", TOP.err_xrf.median())
save4(fig, "Fig_geologists_log", tiff=True, eps=False)
