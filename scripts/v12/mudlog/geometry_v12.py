"""
v12 mud-log geometry for 34/8-1 (six Exlog enclosures) and 34/8-4 S.

Same method as 54_v7_mudlog_geometry.py (comb tracker of the heavy grid lines,
chained to a pixel -> depth table from one anchor read by eye from a printed
depth label; contact sheet of the depth track every 100 m = gate G1). The
functions row_profile / heavy_lines / chain are imported unchanged from script
54. Differences: the line pitch (step_m) is a sheet parameter (10 m on the
1:500 sheet of 34/8-1, 50 m on the 1:1000 plots, 5 m on 34/8-4 S), and where
the sheet is slightly skewed the chain is run on the column side (grid) and,
for the check only, also on the label side (gridL).

Reads only mud-log images. No XRF, no photographs, no labels, no predictions.

Run:  python geometry_v12.py [sheet ...]
"""
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path.home() / "Projects/cuttings-lithology-ml-v2/scripts"))
G = import_module("54_v7_mudlog_geometry")

Image.MAX_IMAGE_PIXELS = None
OUT = Path.home() / "sinkite_ml_work_v2/v12/mudlog"
D81 = Path("/Volumes/T9/DISKOS_Data/161537853/34_8-1/DRILLING")
D84 = Path("/Volumes/T9/DISKOS_Data/161537853/34_8-4_S/DRILLING")

# f: file; pxm: nominal px per m; step_m: spacing of the grid lines that are chained;
# grid: x-range (column side) of the line profile; gridL: x-range on the label side (check only);
# dtrack: x-range of the depth labels (contact-sheet crop); col: start x-range of the cuttings column
# (found again per tile); anchor: (y px, depth m) of a labelled line, read by eye.
SHEETS = {
    "34_8-1_E1": dict(well="34_8-1", f=D81 / "34_8-1_MUD_LOG_REPORT_1_ENCL_1.TIF", pxm=15.75, step_m=10.0,
                      grid=(812, 1787), gridL=None, dtrack=(470, 550), col=(550, 760), anchor=(2351, 300.0)),
    "34_8-1_E2": dict(well="34_8-1", f=D81 / "34_8-1_MUD_LOG_REPORT_1_ENCL_2.TIF", pxm=7.9, step_m=50.0,
                      grid=(1960, 2192), gridL=(140, 340), dtrack=(0, 340), col=(1977, 2122), anchor=(304, 300.0)),
    "34_8-1_E3": dict(well="34_8-1", f=D81 / "34_8-1_MUD_LOG_REPORT_1_ENCL_3.TIF", pxm=7.9, step_m=50.0,
                      grid=(1990, 2192), gridL=(140, 340), dtrack=(0, 340), col=(1992, 2134), anchor=(277, 300.0)),
    "34_8-4S": dict(well="34_8-4_S", f=D84 / "34_8-4_S_MUD_LOG_MD_PLOT_1.TIF", pxm=23.62, step_m=5.0,
                    grid=(1300, 2390), gridL=None, dtrack=(885, 975), col=(966, 1203), anchor=(3214, 350.0)),
}


# x-range of the printed depth labels (interior of the depth track) for the objective label check
LABEL_X = {"34_8-1_E1": (487, 524), "34_8-1_E2": (0, 125), "34_8-1_E3": (0, 125), "34_8-4S": (895, 945)}


# depth span of the printed plot (header log interval / plot axis)
SPAN = {"34_8-1_E1": (350, 3610), "34_8-1_E2": (300, 3650), "34_8-1_E3": (300, 3650), "34_8-4S": (332, 4150)}


def load(sheet):
    return Image.open(SHEETS[sheet]["f"])


def font(size):
    for f in ("/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def chain_table(im, cfg, x_range, anchor_y):
    """Comb tracker (script 54) on the profile of x_range, started at the peak nearest anchor_y."""
    s = cfg["pxm"] * cfg["step_m"]
    prof = G.row_profile(im, *x_range)
    pk, ph = G.heavy_lines(prof, s)
    j = np.argmin(np.abs(pk - anchor_y))
    assert abs(pk[j] - anchor_y) < 0.2 * s, ("anchor is not on a detected line", pk[j], anchor_y)
    ys, hit, k0 = G.chain(prof, pk[j], s, im.size[1])
    d = cfg["anchor"][1] + cfg["step_m"] * (np.arange(len(ys)) - k0)
    return pd.DataFrame({"y": ys, "depth_m": d, "detected": hit}), pk


def calibrate(sheet, im=None):
    cfg = SHEETS[sheet]
    im = im or load(sheet)
    t, pk = chain_table(im, cfg, cfg["grid"], cfg["anchor"][0])
    tl = None
    if cfg["gridL"]:
        tl, _ = chain_table(im, cfg, cfg["gridL"], cfg["anchor"][0])
    sp = np.diff(t.y)
    print(f"{sheet}: {len(t)} lines, detected {t.detected.mean():.2f}, depth {t.depth_m.min():.0f}-{t.depth_m.max():.0f} m, "
          f"spacing px/{cfg['step_m']:.0f} m median {np.median(sp):.2f} (p1 {np.percentile(sp, 1):.1f}, p99 {np.percentile(sp, 99):.1f}, "
          f"min {sp.min():.1f}, max {sp.max():.1f})")
    if tl is not None:
        n = min(len(t), len(tl))
        print(f"   label side vs column side: first {tl.y.iloc[0] - t.y.iloc[0]:.0f}, median {np.median(tl.y.values[:n] - t.y.values[:n]):.1f}, "
              f"last {tl.y.iloc[-1] - t.y.iloc[-1]:.0f} px (len {len(tl)} vs {len(t)})")
    return t, tl


def contact_sheet(sheet, t, tl, im, step=100.0, half_m=8.0):
    """Depth-track crops centred on every `step` m line, predicted y in red. For the 1:1000 plots two
    panels per depth: labels (label-side chain) and the lithology column (column-side chain)."""
    cfg = SHEETS[sheet]
    hp = int(half_m * cfg["pxm"])
    H = im.size[1]
    f = font(12)
    panels = []
    rows = t[np.isclose(t.depth_m % step, 0)]
    for r in rows.itertuples():
        y = int(round(r.y))
        if y - hp < 0 or y + hp > H:
            continue
        parts = []
        if tl is not None:
            rl = tl[np.isclose(tl.depth_m, r.depth_m)]
            if len(rl) == 0:
                continue
            yl = int(round(rl.y.iloc[0]))
            parts.append((cfg["dtrack"][0], cfg["dtrack"][1], yl))
            parts.append((cfg["col"][0] - 30, cfg["col"][1] + 30, y))
        else:
            parts.append((cfg["dtrack"][0] - 40, cfg["col"][1] + 40, y))
        tiles = []
        for x0, x1, yy in parts:
            c = im.crop((x0, yy - hp, x1, yy + hp)).convert("RGB")
            s = 150 / c.size[1]
            c = c.resize((max(1, int(c.size[0] * s)), 150))
            ImageDraw.Draw(c).line([(0, 75), (c.size[0], 75)], fill=(255, 0, 0), width=1)
            tiles.append(c)
        w = sum(c.size[0] for c in tiles) + 3 * (len(tiles) - 1)
        p = Image.new("RGB", (w, 150), (0, 120, 255))
        xx = 0
        for c in tiles:
            p.paste(c, (xx, 0))
            xx += c.size[0] + 3
        dr = ImageDraw.Draw(p)
        dr.rectangle([0, 0, 62, 13], fill=(255, 255, 255))
        dr.text((2, 0), f"{r.depth_m:.0f} {'' if r.detected else '?'}", fill=(255, 0, 0), font=f)
        panels.append(p)
    if not panels:
        return
    w = max(p.size[0] for p in panels)
    ncol = max(1, 1500 // (w + 4))
    nrow = int(np.ceil(len(panels) / ncol))
    sheet_im = Image.new("RGB", (ncol * (w + 4), nrow * 154), (255, 255, 255))
    for i, p in enumerate(panels):
        sheet_im.paste(p, ((i % ncol) * (w + 4), (i // ncol) * 154))
    sheet_im.save(OUT / "calib" / f"{sheet}_G1.png")
    return len(panels)


def _groups(rows, gap):
    """Runs of row indices separated by at most `gap`."""
    if len(rows) == 0:
        return []
    out, a, b = [], rows[0], rows[0]
    for r in rows[1:]:
        if r - b <= gap:
            b = r
        else:
            out.append((a, b))
            a = b = r
    out.append((a, b))
    return out


def label_offsets(sheet, t, im, x_range, step=100.0, half_m=6.0, label_h_m=None):
    """Objective check of the calibration against the printed labels (gate G1): for every labelled
    line (every `step` m) the ink of the printed label inside x_range (vertical borders removed) is
    found around the predicted line and its centre compared with the line. Returns a DataFrame
    (depth_m, offset_m = label centre - line, positive = label centre lower on the sheet)."""
    cfg = SHEETS[sheet]
    hp = int(half_m * cfg["pxm"])
    rows = []
    for r in t[np.isclose(t.depth_m % step, 0)].itertuples():
        y = int(round(r.y))
        if y - hp < 0 or y + hp > im.size[1]:
            continue
        a = np.asarray(im.crop((x_range[0], y - hp, x_range[1], y + hp)).convert("L")) < 110
        a[:, a.mean(0) > 0.5] = False  # vertical borders
        ink = a.sum(1) >= 3
        gs = [g for g in _groups(np.where(ink)[0], 14) if g[1] - g[0] >= 0.25 * cfg["pxm"] * 4]
        if not gs:
            continue
        g = min(gs, key=lambda g: abs(0.5 * (g[0] + g[1]) - hp))
        rows.append({"depth_m": r.depth_m, "offset_m": (0.5 * (g[0] + g[1]) - hp) / cfg["pxm"],
                     "label_h_m": (g[1] - g[0]) / cfg["pxm"], "detected": r.detected})
    return pd.DataFrame(rows)


def main():
    (OUT / "calib").mkdir(parents=True, exist_ok=True)
    for sheet in (sys.argv[1:] or SHEETS):
        im = load(sheet)
        t, tl = calibrate(sheet, im)
        t.to_csv(OUT / "calib" / f"{sheet}_depth_table.csv", index=False)
        if tl is not None:
            tl.to_csv(OUT / "calib" / f"{sheet}_depth_table_labelside.csv", index=False)
        n = contact_sheet(sheet, t, tl, im)
        print(f"   G1 contact sheet: {n} depths")
        # objective label check: label ink centre vs the line (label-side chain where there is one)
        o = label_offsets(sheet, tl if tl is not None else t, im, LABEL_X[sheet])
        lo, hi = SPAN[sheet]
        o = o[(o.depth_m >= lo) & (o.depth_m <= hi)]  # labels inside the printed sheet only
        o = o[(o.label_h_m > 0.6 * o.label_h_m.median()) & (o.label_h_m < 1.5 * o.label_h_m.median())]  # drop cut / contaminated label ink
        o.to_csv(OUT / "calib" / f"{sheet}_G1_check.csv", index=False)
        dev = o.offset_m - o.offset_m.median()
        print(f"   label-centre minus line: median {o.offset_m.median():+.2f} m (placement convention), "
              f"deviation from median max {dev.abs().max():.2f} m, p95 {dev.abs().quantile(.95):.2f} m, n={len(o)}")


if __name__ == "__main__":
    main()
