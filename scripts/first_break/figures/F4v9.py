"""Fig_ten_wells_teach (v5): (a) hole, labelled schematic; (b) real photograph 34/7-6 1250 m (the bag of the gamma-ray figure) cropped to the
area that holds the 16 tiles, true positions from scripts/04_prepare_patches.py; (c) the 2021 test bags of eleven wells, one tile per bag."""
import ast
import pandas as pd
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle
from style5 import *

WF, HF = 170, 52
WELL, BAG = "34_7-6", 1250
PATCH = Path.home() / "sinkite_ml_data_v2/patches"

# ---------------------------------------------------------------- data
src = (REPO / "scripts/04_prepare_patches.py").read_text()
val = lambda k: ast.literal_eval(next(l.split("=", 1)[1].split("#")[0].strip() for l in src.splitlines() if l.startswith(k + " =")))
CROP, TILE, GRID = val("CROP"), val("TILE"), val("GRID")
xs = [round(CROP[0] + i * (CROP[2] - CROP[0] - TILE) / (GRID - 1)) for i in range(GRID)]
ys = [round(CROP[1] + j * (CROP[3] - CROP[1] - TILE) / (GRID - 1)) for j in range(GRID)]
assert (xs, ys, TILE, GRID) == ([260, 1943, 3625, 5308], [260, 1136, 2012, 2888], 672, 4) and round(TILE / 140, 1) == 4.8
p = pd.read_csv(WORK / "v7/step1_predictions.csv")
p = p[p.in_S]
WELLS = ["24_9-3", "24_9-4", "34_4-6", "34_4-7", "34_7-1", "34_7-4", "34_7-6", "34_7-9", "34_7-10", "34_8-3", "34_8-3_A"]
assert len(p) == 2021 and sorted(WELLS) == sorted(p.well.unique()) and BAG in p.depth_m[p.well == WELL].values
sp_ = p.sort_values(["well", "depth_m"]).groupby("well").depth_m.diff().dropna()
assert sp_.between(3, 10).mean() > 0.95, sp_.describe()          # bag spacing 3-10 m
print("bag spacing within 3-10 m:", round(sp_.between(3, 10).mean(), 3))

fig = figure(WF, HF)
c = axes(fig, 0, 0, WF, HF, zorder=-5)
c.set_xlim(0, WF); c.set_ylim(0, HF); c.axis("off")
TOP, MIDY = 44.0, 30.0
for x, l, m in ((1, "(a)", "A bag mixes 3–10 m of hole"), (51, "(b)", "One bag, two readings"), (103.5, "(c)", "Ten wells teach; one is held out")):
    letter(fig, x, HF - 1.2, l); msg(fig, x + 5.6, HF - 3.9, m)

# ---------------------------------------------------------------- (a) schematic
rng = np.random.default_rng(11)
CLAY, WALL, MUD = "#C9C6BD", "#5B5248", "#F6F4EF"
X0, X1, H0, H1, Y0, Y1 = 1.4, 21.4, 7.4, 15.4, 2.4, TOP
BIT = 7.2
c.add_patch(Rectangle((X0, Y0), X1 - X0, Y1 - Y0, fc=CLAY, ec="none"))
for yb, h in ((9.6, 3.6), (17.0, 1.2), (33.0, 2.4)):
    c.add_patch(Rectangle((X0, yb), X1 - X0, h, fc=SANDC, ec="none"))
wy = np.linspace(BIT - 1.6, Y1, 60)
bulge = 1.6 * np.exp(-((wy - 37.4) / 1.3) ** 2)
lw_, rw_ = H0 + rng.normal(0, 0.09, 60), H1 + rng.normal(0, 0.09, 60) + bulge
c.add_patch(Polygon(np.r_[np.c_[lw_, wy], np.c_[rw_, wy][::-1]], closed=True, fc=MUD, ec="none"))
for w_ in (lw_, rw_):
    c.plot(w_, wy, color=WALL, lw=0.7)
c.plot([lw_[0], rw_[0]], [wy[0]] * 2, color=WALL, lw=0.7)
c.add_patch(Rectangle((10.7, BIT), 1.4, Y1 - BIT, fc="#A9B0B5", ec=WALL, lw=0.5, zorder=4))
c.add_patch(Polygon([(8.2, BIT + 0.6), (14.6, BIT + 0.6), (13.8, BIT - 1.5), (9.0, BIT - 1.5)], fc="#4A4F54", ec="none", zorder=4))


def chip(cx, cy, r, col):
    an = np.linspace(0, 2 * np.pi, 6, endpoint=False) + rng.uniform(-0.3, 0.3, 6)
    rr = r * rng.uniform(0.75, 1.1, 6)
    c.add_patch(Polygon(np.c_[cx + rr * np.cos(an), cy + rr * np.sin(an)], fc=col, ec=WALL, lw=0.25, zorder=5))


for xa, xb in ((8.1, 10.1), (12.7, 14.8)):
    for i, yy in enumerate(np.linspace(BIT + 2.2, Y1 - 6.4, 17)):
        chip(rng.uniform(xa, xb), yy + rng.uniform(-0.5, 0.5), rng.uniform(0.3, 0.55), SANDC if i % 3 == 1 else "#A79F90")
for cx, cy, r in ((15.4, 37.2, 0.8), (14.2, 35.9, 0.65), (13.7, 33.4, 0.6)):
    chip(cx, cy, r, "#6E5F4E")
for x in (9.1, 13.7):
    c.add_patch(FancyArrowPatch((x, TOP - 5.0), (x, TOP + 0.4), arrowstyle="-|>", mutation_scale=6, lw=0.9, color="#111111", shrinkA=0, shrinkB=0, zorder=6))
c.plot([22.2, 23.2, 23.2, 22.2], [20.2, 20.2, 8.2, 8.2], color="#111111", lw=0.8)
for y, tx, xe, ye in ((41.8, "chips lag\nbehind the bit", 14.4, 41.8), (34.2, "cavings mixed in", 16.4, 36.8)):
    c.text(24.8, y, tx, fontsize=7, ha="left", va="center", linespacing=1.1)
    c.plot([24.3, xe], [y, ye], color=REF, lw=0.5, zorder=6)
c.text(24.8, 14.2, "one bag: rock from\n3–10 m of hole;\n50 g is washed", fontsize=7, ha="left", va="center", linespacing=1.15)
c.text(24.8, 3.4, "schematic", fontsize=7, ha="left", va="center", color=REF)

# ---------------------------------------------------------------- (b) photograph, cropped to the tiled area (no ruler, no label box)
PX, PW, VB = 51.0, 48.0, (230, 230, 5998, 3590)           # px left, top, right, bottom
PH = PW * (VB[3] - VB[1]) / (VB[2] - VB[0])
im = Image.open(T9 / f"Wells/{WELL}/DRILLING/{WELL}_CUTTINGS_PHOTO_M_{BAG * 100}_W_1.JPG").convert("RGB")
assert im.size == (6000, 4000)
a = axes(fig, PX, TOP - PH, PW, PH)
a.imshow(np.asarray(im.crop(VB).resize((round(PW / 25.4 * 600), round(PH / 25.4 * 600)), Image.LANCZOS)), extent=(VB[0], VB[2], VB[3], VB[1]), interpolation="none", aspect="auto")
a.axis("off")
for x in xs:
    for y in ys:
        a.add_patch(Rectangle((x, y), TILE, TILE, fc="none", ec="black", lw=1.1, joinstyle="miter"))
        a.add_patch(Rectangle((x, y), TILE, TILE, fc="none", ec="white", lw=0.6, joinstyle="miter"))
PXM = PW / (VB[2] - VB[0]) * 140                          # mm on the page per mm of rock
print("photo: page mm per rock mm", round(PXM, 2))
sy = TOP - PH - 2.1
c.plot([PX + PW - 5 * PXM, PX + PW], [sy, sy], color="#111111", lw=1.2, solid_capstyle="butt")
c.text(PX + PW - 5 * PXM - 1.0, sy, "5 mm", fontsize=7, ha="right", va="center")
for y, mk, col, tx, tc in ((9.6, MK["photo"], PHOTO, "photograph (16 tiles): the question", PTEXT), (5.9, MK["xrf"], XRF, "measured Si/Al of the same washed\nsample: the answer", XRF)):
    c.plot([PX + 1.0], [y], marker=mk, ms=4.2, mfc=col, mec="none", ls="")
    c.text(PX + 3.4, y + 1.22, tx, fontsize=7, ha="left", va="top", color=tc, linespacing=1.1)

# ---------------------------------------------------------------- (c) eleven wells
CX, CW, ZB, YC = 112.0, 55.0, 3000, 12.6
d = axes(fig, CX, YC, CW, TOP - YC)
d.set_xticks([]); d.set_yticks([0, 1000, 2000, 3000]); d.set_ylabel("Depth (m)", labelpad=1.5)
d.spines["bottom"].set_visible(False); d.spines["left"].set_visible(False); d.tick_params(axis="y", length=0, pad=1.5)
for yy in (0, 1000, 2000, 3000):
    d.axhline(yy, color="#DDE1E4", lw=0.4, zorder=0)
n = 0
for k, w in enumerate(WELLS):
    dd = p[p.well == w].sort_values("depth_m").depth_m.values
    tops_ = [max(dd[i - 1], x - 10) if i else x - 10 for i, x in enumerate(dd)]      # bag interval: to the bag above, at most 10 m
    NX, MPP = round(0.72 * CW / 11.2 / 25.4 * 600), ZB / ((TOP - YC) / 25.4 * 600)   # m per pixel at 600 dpi
    lo, hi = tops_[0], dd[-1]
    col = np.full((int(np.ceil((hi - lo) / MPP)), NX, 3), 255, np.uint8)
    for dep, tp in zip(dd, tops_):
        pa = Image.open(PATCH / w / f"{w}_CUTTINGS_PHOTO_M_{round(dep * 100)}_W_1__r1c1.jpg").convert("RGB")
        i0, i1 = int(round((tp - lo) / MPP)), int(round((dep - lo) / MPP))
        h = max(1, i1 - i0)
        ph = pa.width * h / NX                            # central band of the tile at true proportions: no stretching
        col[max(i0, 0):max(i1, i0 + 1)] = np.asarray(pa.resize((NX, h), Image.LANCZOS, box=(0, (pa.height - ph) / 2, pa.width, (pa.height + ph) / 2)))
        n += 1
    held = w == WELL
    d.imshow(col, extent=(k - 0.36, k + 0.36, hi, lo), aspect="auto", interpolation="none", zorder=2)
    ex, ez = (0.08, 22) if held else (0, 0)
    d.add_patch(Rectangle((k - 0.36 - ex, lo - ez), 0.72 + 2 * ex, hi - lo + 2 * ez, fc="none", ec="#111111" if held else "#9AA2A9", lw=1.6 if held else 0.9, zorder=3, joinstyle="miter"))
    xk, tier = CX + CW * (k + 0.6) / 11.2, k % 2
    c.plot([xk, xk], [YC - 0.2, YC - (4.6 if tier else 1.0)], color="#9AA2A9", lw=0.4)
    last = k == 10                                        # the longest name is set flush with the right edge
    c.text(WF - 0.5 if last else xk, YC - (4.9 if tier else 1.3), name(w), fontsize=7, ha="right" if last else "center", va="top", color=XRF if held else "#4F5860", fontweight="bold" if held else "normal")
    if held:
        d.text(k, lo - 70, "held\nout", fontsize=7, ha="center", va="bottom", linespacing=1.0)
d.set_ylim(ZB, 0); d.set_xlim(-0.6, 10.6)
d.text(10.5, 190, "each well takes its turn", fontsize=7, ha="right", va="center")
d.text(1.75, 2560, "grey: ten wells teach, with Si/Al\nblack: held out, Si/Al kept out;\nits photos set only its own scale", fontsize=7, ha="left", va="center", linespacing=1.2)
assert n == 2021
for x in (48.6, 101.3):
    c.add_patch(Polygon([(x - 0.8, MIDY + 1.5), (x + 0.8, MIDY), (x - 0.8, MIDY - 1.5)], closed=True, fc=REF, ec="none"))
save4(fig, "Fig_ten_wells_teach", tiff=True, eps=False)
