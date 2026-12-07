"""F1 (v4). (a) geological location map, UTM 31N ED50; (b) Tampen; (c) Norwegian shelf with the archive; (d) seven real photographs.
Layers: ETOPO 2022 relief on land (NOAA), Sodir structural elements, faults, fields, blocks and exploration wellbores (T9 shape files), Natural Earth land in (c)."""
import warnings, json
import xarray as xr, pyproj, cartopy.io.shapereader as sr, pandas as pd
from matplotlib.colors import LightSource, LinearSegmentedColormap
from matplotlib.patches import PathPatch, Rectangle, Polygon
from matplotlib.path import Path as MPath
import matplotlib.patheffects as pe
from scipy import ndimage as ndi
from shapely.geometry import box as sbox
from shapely.ops import transform as stf, unary_union
from style5 import *
warnings.filterwarnings("ignore")
SHP, NE = T9 / "Shape files", WORK / "conference_talk/geo3d/data/cartopy/shapefiles/natural_earth/physical"
P = pyproj.Transformer.from_crs("EPSG:4230", "EPSG:23031", always_xy=True); W84 = pyproj.Transformer.from_crs("EPSG:4326", "EPSG:23031", always_xy=True); INV = pyproj.Transformer.from_crs("EPSG:23031", "EPSG:4326", always_xy=True)
km = lambda g: stf(lambda x, y, z=None: tuple(np.array(v) / 1e3 for v in P.transform(x, y)), g)
wl = pd.read_csv(RES / "v10/sodir_wellbores_11wells.csv"); utm = {r.wlbWellboreName: (r.wlbEwUtm / 1e3, r.wlbNsUtm / 1e3) for r in wl.itertuples()}; assert len(utm) == 11
for r in wl.itertuples():
    x, y = P.transform(r.wlbEwDecDeg, r.wlbNsDecDeg); assert np.hypot(x - r.wlbEwUtm, y - r.wlbNsUtm) < 2
HALO = [pe.withStroke(linewidth=1.9, foreground="white")]; SOFT = [pe.withStroke(linewidth=1.6, foreground="#f6f3ea")]
SEACOL, COAST, FLD, FLDE, WCOL = "#EFEBDF", "#6f6859", "#EBD89C", "#9A7B2A", "#111111"
TOP = {"Deep Cretaceous Basin": "#A9C3D6", "Shallow Cretaceous Basin in Platform": "#CFDFE2", "Pre-Jurassic Basin in Platform": "#CFDFE2", "Terraces and Intra-Basinal Elevations": "#CFDFE2", "Cretaceous High": "#EFE9DB", "Platform": "#EFE9DB", "Palaeozoic High in Platform": "#EFE9DB"}
def rd(n): return [r for r in sr.Reader(str(SHP / f"{n}.shp"), encoding="utf-8").records() if r.geometry is not None]
def polys(g): return [] if g.is_empty else [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type == "Polygon"]
def lines(g): return [] if g.is_empty else [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if "Line" in p.geom_type]
def pp(p):
    v, c = [], []
    for r in [p.exterior, *p.interiors]:
        q = np.asarray(r.coords)[:, :2]; v.append(q); c += [MPath.MOVETO] + [MPath.LINETO] * (len(q) - 2) + [MPath.CLOSEPOLY]
    return MPath(np.vstack(v), c)
bx = lambda e: sbox(e[0], e[2], e[1], e[3])
R = (383, 646, 6546, 6905); T = (443.6, 478.6, 6796.0, 6834.4)
H_A = 66.0; W_A = H_A * (R[1] - R[0]) / (R[3] - R[2]); print("map a", W_A, round(H_A, 1))
YA = 6.0; TOPY = YA + H_A
HF = 119; fig = figure(170, HF)
for x, s, t in ((0.5, "(b)", "Eleven wells"), (61, "(c)", "Tampen Spur: nine, plus two new"), (126.5, "(d)", "The archive")):
    letter(fig, x, TOPY + 5.6, s); msg(fig, x + 6.2, TOPY + 3.1, t)
# ---- shared layers
st_el = sorted(rd("structural_elements"), key=lambda r: r.attributes["LEVEL_"]); fields = rd("fldArea"); blocks = rd("blkArea")
wb = [r.attributes for r in rd("wlbPoint")]; ex = [a for a in wb if a["well_type"] == "EXPLORATION" and 0 < (a["cmplYear"] or 0) <= 2019]
WLL = np.array([(a["ewDesDeg"], a["nsDesDeg"]) for a in ex]); WB = np.array(P.transform(WLL[:, 0], WLL[:, 1])).T / 1e3; N_EX = len(ex); print("exploration wellbores completed by 2019:", N_EX)
assert N_EX == 1889
def base(a, e, lw):
    a.set_xlim(e[0], e[1]); a.set_ylim(e[2], e[3]); a.set_facecolor(SEACOL); a.set_xticks([]); a.set_yticks([])
    for r in st_el:
        for p in polys(km(r.geometry.buffer(0)).intersection(bx(e))): a.add_patch(PathPatch(pp(p), fc=TOP.get(r.attributes["TOPOGRAPHY"], SEACOL), ec="white", lw=lw, zorder=1))
    for s in a.spines.values(): s.set_visible(True); s.set_linewidth(0.6)
def flds(a, e, lw):
    for f in fields:
        for p in polys(km(f.geometry.buffer(0)).intersection(bx(e))): a.add_patch(PathPatch(pp(p), fc=FLD, ec=FLDE, lw=lw, zorder=3))
# ---- (a)
A = axes(fig, 8, YA, W_A, H_A); base(A, R, 0.3); flds(A, R, 0.2)
d = xr.open_dataset(SRC / "data/geo/etopo2022_15s_57-63.5N.nc", engine="scipy"); Z = d.z.values; la, lo = d.latitude.values, d.longitude.values
gx = np.arange(R[0], R[1], 0.3); gy = np.arange(R[2], R[3], 0.3); X, Y = np.meshgrid(gx, gy); L, B = INV.transform(X * 1e3, Y * 1e3)
z = ndi.map_coordinates(Z, [(B - la[0]) / (la[1] - la[0]), (L - lo[0]) / (lo[1] - lo[0])], order=1); land = ndi.gaussian_filter(z, 0.7) > 0
hs = LightSource(azdeg=315, altdeg=45).hillshade(ndi.gaussian_filter(z, 1.2), vert_exag=3, dx=300, dy=300)
LI = LinearSegmentedColormap.from_list("l", ["#9a917e", "#cfc8b8", "#f0ece3"])(np.clip(hs, 0, 1)); BG = np.ones_like(LI); lab = LI.copy(); lab[~land, 3] = 0
A.imshow(lab, extent=(R[0], R[1], R[2], R[3]), origin="lower", zorder=2, interpolation="nearest", aspect="auto"); A.contour(gx, gy, ndi.gaussian_filter(z, 0.9), levels=[0], colors=COAST, linewidths=0.3, zorder=2.1)
quad = unary_union([x.geometry.buffer(1e-4) for x in rd("qadArea") if x.geometry.bounds[1] < 63 and x.geometry.bounds[3] > 58]); sect = max(polys(quad), key=lambda p: p.area).exterior.intersection(sbox(0.5, 57, 2.6, 63))
for ln in lines(sect): c = np.asarray(km(ln).coords); A.plot(c[:, 0], c[:, 1], color="#333333", lw=0.8, ls=(0, (6, 2, 1.2, 2)), zorder=4)
grat = dict(color="white", lw=0.35, zorder=2.6)
for v in (59, 60, 61, 62): x, y = W84.transform(np.linspace(0, 7, 200), np.full(200, v)); A.plot(np.array(x) / 1e3, np.array(y) / 1e3, **grat)
for v in (1, 2, 3, 4, 5, 6): x, y = W84.transform(np.full(200, v), np.linspace(58, 63, 200)); A.plot(np.array(x) / 1e3, np.array(y) / 1e3, **grat)
A.plot(WB[:, 0], WB[:, 1], ls="", marker="o", ms=0.95, mfc="#39434b", mec="none", zorder=4.5)
U = np.array(list(utm.values())); A.plot(U[:, 0], U[:, 1], ls="", marker="o", ms=3.4, mfc=WCOL, mec="white", mew=0.5, zorder=8)
A.add_patch(Rectangle((T[0], T[2]), T[1] - T[0], T[3] - T[2], fc="none", ec=BLACK, lw=1.0, zorder=7)); A.text(T[1] + 3, T[3] + 1, "(c)", fontsize=7.5, fontweight="bold", va="top", path_effects=HALO, zorder=9)
for t, x, y, rot in (("East\nShetland\nBasin", 410, 6773, 0), ("Viking\nGraben", 487, 6733, 0), ("Horda\nPlatform", 551, 6727, 0), ("Utsira\nHigh", 480, 6577, 0), ("Stord\nBasin", 541, 6640, 0), ("", 415, 6897, 0), ("Tampen Spur", 508, 6849, 0), ("", 407, 6655, 0)):
    A.text(x, y, t, fontsize=7, style="italic", ha="center", va="center", color="#24435c", linespacing=1.12, path_effects=HALO, zorder=6)
A.annotate("24/9-3\n24/9-4", xy=(utm["24/9-3"][0] - 1.8, utm["24/9-3"][1]), xytext=(386, 6602), fontsize=7.2, fontweight="bold", va="center", ha="left", linespacing=0.95, path_effects=HALO, zorder=9, arrowprops=dict(arrowstyle="-", lw=0.6, color=BLACK, shrinkA=1, shrinkB=1))
A.text(441.5, 6694, "UK", fontsize=7.2, ha="right", va="center", color="#333333", path_effects=HALO, zorder=6); A.text(446.5, 6694, "NO", fontsize=7.2, ha="left", va="center", color="#333333", path_effects=HALO, zorder=6)
for t, lo_, la_ in (("Bergen", 5.32, 60.39), ("Florø", 5.03, 61.6)):
    x, y = np.array(W84.transform(lo_, la_)) / 1e3; A.plot(x, y, marker="s", ms=2.4, color=BLACK, zorder=8); A.text(x - 6, y, t, fontsize=7, ha="right", va="center", path_effects=HALO, zorder=8)
A.text(632, 6790, "NORWAY", fontsize=7, rotation=90, ha="center", va="center", color="#4a4437", path_effects=HALO, zorder=6)
tx = [(INV.transform(R[0] * 1e3, y * 1e3)[1], y) for y in np.linspace(R[2], R[3], 4000)]; bt = [(INV.transform(x * 1e3, R[2] * 1e3)[0], x) for x in np.linspace(R[0], R[1], 4000)]; at = lambda v, LL: min(LL, key=lambda q: abs(q[0] - v))[1]
A.set_yticks([at(v, tx) for v in (59.5, 60, 61, 62)][1:]); A.set_yticklabels([f"{v}°N" for v in (60, 61, 62)], rotation=90, va="center"); A.set_xticks([at(v, bt) for v in (1, 2, 3, 4, 5)]); A.set_xticklabels([f"{v}°E" for v in (1, 2, 3, 4, 5)])
A.plot([575, 625], [6560, 6560], color=BLACK, lw=1.8, solid_capstyle="butt", zorder=9); A.text(600, 6564, "50 km", fontsize=7, ha="center", va="bottom", path_effects=HALO, zorder=9)
A.annotate("", xy=(637, 6604), xytext=(637, 6584), arrowprops=dict(arrowstyle="-|>", lw=0.8, color=BLACK, mutation_scale=7), zorder=9); A.text(637, 6582, "N", fontsize=7, ha="center", va="top", path_effects=HALO, zorder=9)
from shapely.geometry import Point
CHK = {"East Shetland Basin": (410, 6773), "Viking Graben": (487, 6733), "Horda Platform": (551, 6727), "Utsira High": (480, 6580), "Stord Basin": (541, 6640), "Møre Basin": (415, 6897), "Tampen Spur": (508, 6849), "East Shetland Platform": (407, 6655)}
for nm, (x, y) in CHK.items():
    hit = {v for r in st_el for v in (r.attributes["NAME"], r.attributes["LEVEL2NAME"]) if km(r.geometry.buffer(0)).contains(Point(x, y))}; print("label", nm, "in", hit, "" if nm in hit else "  <-- WRONG")
# ---- (b)
HB = H_A; WB_ = HB * (T[1] - T[0]) / (T[3] - T[2]); YB = YA; print("b", WB_); Bx = axes(fig, 62, YB, WB_, HB); base(Bx, T, 0.5); flds(Bx, T, 0.5)
fj = json.load(open(WORK / "conference_talk/geo3d/data/sodir/faults.geojson"))
from shapely.geometry import shape
for f in fj["features"]:
    if f["geometry"] is None: continue
    for ln in lines(km(shape(f["geometry"])).intersection(bx(T))): c = np.asarray(ln.coords); Bx.plot(c[:, 0], c[:, 1], color="#5d6b75", lw=0.5, zorder=2.5)
for r in blocks:
    for p in polys(km(r.geometry.buffer(0))):
        if p.intersects(bx(T)): Bx.add_patch(PathPatch(pp(p), fc="none", ec="white", lw=0.8, zorder=3.4))
for t, x, y, ha, va in (("34/4", 450.2, 6833.8, "left", "top"), ("34/5", 465.0, 6833.8, "left", "top"), ("34/7", 464.0, 6818.3, "right", "top"), ("34/8", 465.0, 6818.3, "left", "top")):
    Bx.text(x, y, t, fontsize=7, color="#5c5c5c", ha=ha, va=va, path_effects=HALO, zorder=5)
Bx.plot(WB[:, 0], WB[:, 1], ls="", marker="o", ms=2.3, mfc="#39434b", mec="white", mew=0.3, zorder=5)
for t, x, y in (("Snorre", 456.6, 6823.3), ("Vigdis", 454.0, 6803.2), ("Visund", 475.4, 6802.2)):
    Bx.text(x, y, t, fontsize=7.2, style="italic", ha="center", va="center", color="#5b4608", path_effects=HALO, zorder=6)
off = {"34/4-6": (0.9, 0, "left", "center"), "34/4-7": (0.9, 0, "left", "center"), "34/7-9": (0.0, 1.35, "center", "center"), "34/7-1": (0.9, -0.2, "left", "center"), "34/7-4": (-0.9, 0.1, "right", "center"), "34/7-6": (-0.9, 0, "right", "center"), "34/7-10": (-0.9, -0.1, "right", "center")}
for k, (dx, dy, ha, va) in off.items(): Bx.text(utm[k][0] + dx, utm[k][1] + dy, k, fontsize=7.5, fontweight="bold", ha=ha, va=va, path_effects=HALO, zorder=9)
k = "34/8-3"; Bx.text(utm[k][0] - 0.9, utm[k][1] + 1.2, "34/8-3\n34/8-3 A", fontsize=7.5, fontweight="bold", ha="right", va="center", linespacing=0.95, path_effects=HALO, zorder=9)
for k, (x, y) in utm.items():
    if k.startswith("34"): Bx.plot(x, y, marker="o", ms=5.6, mfc=WCOL, mec="white", mew=0.8, zorder=8)
NEWW = {"34/8-1": (2.432658, 61.364861), "34/8-4 S": (2.421853, 61.324883)}   # wlbPoint (ED50), surface locations; scored blind (v11, v12)
for k, (lo_, la_) in NEWW.items():
    x, y = np.array(P.transform(lo_, la_)) / 1e3; assert T[0] < x < T[1] and T[2] + 1 < y < T[3]
    Bx.plot(x, y, marker="o", ms=5.0, mfc="white", mec="#111111", mew=1.2, zorder=8)
    Bx.text(x - 0.9, y, k, fontsize=7.5, fontweight="bold", ha="right", va="center", path_effects=HALO, zorder=9)
Bx.plot([472.8, 477.8], [6797.4, 6797.4], color=BLACK, lw=1.8, solid_capstyle="butt", zorder=9); Bx.text(475.3, 6797.8, "5 km", fontsize=7, ha="center", va="bottom", path_effects=HALO, zorder=9)
# ---- (c) shelf
LC = pyproj.Proj("+proj=lcc +lat_1=60 +lat_2=72 +lat_0=66 +lon_0=14 +ellps=WGS84"); lc = lambda x, y: tuple(np.array(v) / 1e3 for v in LC(x, y))
Hc = 43.0; Wc = 42.5; C = axes(fig, 126.5, TOPY - Hc, Wc, Hc); cx, cy = 25, -30; hh = 1190; C.set_ylim(cy - hh, cy + hh); C.set_xlim(cx - hh * Wc / Hc, cx + hh * Wc / Hc); C.set_facecolor("#E8EEF2"); C.set_xticks([]); C.set_yticks([])
for s in C.spines.values(): s.set_visible(True); s.set_linewidth(0.6)
for f in ("ne_10m_land", "ne_10m_minor_islands"):
    for g in sr.Reader(str(NE / f"{f}.shp")).geometries():
        for p in polys(g.buffer(0).intersection(sbox(-15, 50, 50, 74.5))):
            q = np.array(lc(*np.asarray(p.exterior.coords)[:, :2].T)).T; C.add_patch(Polygon(q, fc="#D9D3C5", ec=COAST, lw=0.2, zorder=1))
m = np.array(lc(WLL[:, 0], WLL[:, 1])).T; C.plot(m[:, 0], m[:, 1], ls="", marker="o", ms=0.75, mfc="#39434b", mec="none", zorder=3)
e = [(R[0], R[2]), (R[1], R[2]), (R[1], R[3]), (R[0], R[3]), (R[0], R[2])]; q = np.array([lc(*INV.transform(a * 1e3, b * 1e3)) for a, b in e]); C.plot(q[:, 0], q[:, 1], color=BLACK, lw=0.9, zorder=4); C.text(q[:, 0].max() - 160, q[:, 1].max() + 35, "(b)", fontsize=7.5, fontweight="bold", ha="right", va="bottom", path_effects=HALO, zorder=5)
C.text(0.04, 0.975, f"{N_EX} exploration\nwellbores,\n1966–2019", transform=C.transAxes, fontsize=7, va="top", ha="left", linespacing=1.05, path_effects=HALO, zorder=5)
C.text(-125, -585, "", fontsize=7, rotation=0, ha="center", va="center", color="#4a4437", zorder=5)
print("first completion year", min(a["cmplYear"] for a in ex))
# ---- key under (b),(c)
ky = TOPY - Hc - 5.0
def sw(x, y, fc, t, ec="#8b8b8b"):
    fig.add_artist(Rectangle((x / 170, (y - 1.2) / HF), 4 / 170, 2.4 / HF, fc=fc, ec=ec, lw=0.4, transform=fig.transFigure)); fig.text((x + 5.2) / 170, y / HF, t, fontsize=7, va="center")
def dot(x, y, ms, fc, t, mew=0.4): fig.add_artist(plt.Line2D([x / 170], [y / HF], marker="o", ms=ms, mfc=fc, mec="white", mew=mew, ls="")); fig.text((x + 3) / 170, y / HF, t, fontsize=7, va="center")
dot(128.6, ky, 5.2, WCOL, "11 tested", 0.8); fig.add_artist(plt.Line2D([144.2 / 170], [ky / HF], marker="o", ms=4.6, mfc="white", mec="#111111", mew=1.1, ls="")); fig.text(147.2 / 170, ky / HF, "2 new", fontsize=7, va="center"); dot(158.5, ky, 3.2, "#39434b", "other")
ky -= 4.2; sw(127, ky, FLD, "field", FLDE); fig.add_artist(plt.Line2D([147.4 / 170, 150.6 / 170], [ky / HF] * 2, color="#5d6b75", lw=0.7)); fig.text(152 / 170, ky / HF, "fault", fontsize=7, va="center")
for c, t_ in (("#A9C3D6", "deep basin (Cretaceous)"), ("#CFDFE2", "shallower basin or terrace"), ("#EFE9DB", "platform or high")):
    ky -= 4.2; sw(127, ky, c, t_)
# ---- (d) plate
PL = [("24_9-3", 470, "sand", "Utsira, 100%"), ("24_9-3", 1400, "sand", "Hordaland, 100%"), ("34_7-9", 1300, "claystone", "Hordaland, 100%"), ("34_7-4", 1700, "tuff", "Balder, 80%"), ("24_9-3", 2845, "carbonate", "Shetland, 90%"), ("34_7-9", 2773, "sand", "Lunde, 100%"), ("34_8-3", 3282, "coal", "Statfjord, 80%")]
json.dump(PL, open(SRC / "data/F1_plate.json", "w"))
s, g = 22.6, 1.75; y0 = HF - 5.4 - s; letter(fig, 0.5, HF - 0.3, "(a)"); msg(fig, 6.7, HF - 2.9, "Seven bags, as photographed"); fig.text(50 / 170, (HF - 2.9) / HF, "each frame 20 × 20 mm of washed cuttings", fontsize=7, color=REF, va="baseline")
for i, (w, dd, t, lab) in enumerate(PL):
    im = Image.open(T9 / f"Wells/{w}/DRILLING/{w}_CUTTINGS_PHOTO_M_{dd*100}_W_1.JPG").convert("RGB").crop((1600, 600, 4400, 3400)); n = int(s / 25.4 * 600); im = im.resize((n, n), Image.LANCZOS)
    x = 0.6 + i * (s + g); p = axes(fig, x, y0, s, s); p.imshow(np.asarray(im), extent=(0, 20, 0, 20), interpolation="none"); p.set_xticks([]); p.set_yticks([])
    for q in p.spines.values(): q.set_visible(True); q.set_linewidth(0.5)
    pc = lab.split(", ")[1]; fig.text((x + 0.1) / 170, (y0 - 2.3) / HF, t, fontsize=8.2, fontweight="bold", va="center"); fig.text((x + 0.1) / 170, (y0 - 5.5) / HF, f"{name(w)}, {dd} m", fontsize=7.2, va="center"); fig.text((x + 0.1) / 170, (y0 - 8.4) / HF, f"mud log: {pc}", fontsize=7, va="center", color=REF)
    if i == 6: p.add_patch(Rectangle((11.6, 0.5), 7.9, 3.9, fc="white", ec="none", zorder=3)); p.plot([13.0, 18.0], [1.3, 1.3], color=BLACK, lw=1.6, solid_capstyle="butt", zorder=4); p.text(15.5, 1.8, "5 mm", fontsize=7, ha="center", va="bottom", zorder=4)
save4(fig, "Fig_wells_and_archive", tiff=True, eps=False)
