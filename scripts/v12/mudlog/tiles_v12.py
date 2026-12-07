"""
v12 tiles of the mud-log cuttings-lithology column for the readers: 34/8-1
(three sheets with a 0-100 % lithology column) and 34/8-4 S.

Same tiles as 55_v7_mudlog_tiles.py (functions copied unchanged apart from the
sheet dictionary): the column is followed down the sheet (the scans drift
sideways), cut into 40 m tiles and enlarged. The only aids are a depth ruler
from the calibration of geometry_v12.py (left margin) and a 0-100 % ruler (top
and bottom margins) with faint guide lines every 10 % and every 5 m. The 0 and
100 % marks are the left and right borders of the column.

Reads only the mud-log images and the calibration tables. No XRF, no
photographs, no labels, no predictions. The cuttings content is not read
here; the only number taken from the column is its dark-pixel fraction
("ink"), recorded to flag tiles with no drawing at all.

Run:  python tiles_v12.py [sheet ...]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
from scipy.ndimage import uniform_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_v12 as G  # noqa: E402

OUT = G.OUT
TILE_M = 40.0
PAD_M = 2.0
# first / last tile boundary per sheet (header: log interval and total depth)
# 34/8-1: log 348.5-3610 m (sheet 1:500); the 1:1000 plots start at 300 m, TD 3610 m
# 34/8-4 S: log 332-4150 m
RANGE = {"34_8-1_E1": (320, 3640), "34_8-1_E2": (320, 3640), "34_8-1_E3": (320, 3640), "34_8-4S": (320, 4160)}
font = G.font


def col_profile(im, y0, y1, x0, x1):
    a = np.asarray(im.crop((x0, y0, x1, y1)).convert("L"))
    return uniform_filter1d((a < 110).mean(0).astype(np.float64), 5)


def find_column(im, y0, y1, xl, xr, search=45):
    """Left and right border of the column near (xl, xr): the pair of heavy
    vertical lines, a fixed width apart (+/-3 %), with the greatest strength."""
    w = xr - xl
    x0 = max(0, xl - search - 10)
    p = col_profile(im, y0, y1, x0, xr + search + 10)
    best, arg = -1.0, (xl, xr)
    for dl in range(-search, search + 1):
        a = xl + dl
        for ww in range(int(0.97 * w), int(1.03 * w) + 1):
            b = a + ww
            if a - x0 < 0 or b - x0 >= len(p):
                continue
            v = p[a - x0] + p[b - x0] - 0.002 * abs(dl)
            if v > best:
                best, arg = v, (a, b)
    return arg, best


def track_column(sheet, im, t, tops):
    """Column borders for every tile, walking away from the configured one."""
    cfg = G.SHEETS[sheet]
    y_ref = 0.33 * im.size[1]
    ys = [np.interp([d, d + TILE_M], t.depth_m, t.y) for d in tops]
    order = np.argsort([abs(y[0] - y_ref) for y in ys])
    k0 = int(order[0])
    out = {}
    cur = cfg["col"]
    for k in list(range(k0, len(tops))):
        (a, b), v = find_column(im, int(ys[k][0]), int(ys[k][1]), *cur)
        out[k] = (a, b, v)
        cur = (a, b)
    cur = out[k0][:2]
    for k in range(k0 - 1, -1, -1):
        (a, b), v = find_column(im, int(ys[k][0]), int(ys[k][1]), *cur)
        out[k] = (a, b, v)
        cur = (a, b)
    return out


def render(sheet, im, t, d0, xl, xr, zoom):
    pxm = G.SHEETS[sheet]["pxm"]
    w = xr - xl
    mx = int(0.12 * w)  # a little context either side of the column
    ya, yb = np.interp([d0 - PAD_M, d0 + TILE_M + PAD_M], t.depth_m, t.y)
    ya, yb = int(round(ya)), int(round(yb))
    c = im.crop((xl - mx, ya, xr + mx, yb)).convert("RGB")
    c = c.resize((int(c.size[0] * zoom), int(c.size[1] * zoom)), Image.LANCZOS)
    L, T = 92, 40
    out = Image.new("RGB", (c.size[0] + L + 10, c.size[1] + 2 * T), (255, 255, 255))
    out.paste(c, (L, T))
    ov = Image.new("RGBA", out.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f, fs = font(17), font(13)
    X = lambda pct: L + (mx + w * pct / 100.0) * zoom
    Y = lambda dep: T + (np.interp(dep, t.depth_m, t.y) - ya) * zoom
    for pct in range(0, 101, 10):
        x = X(pct)
        d.line([(x, T), (x, T + c.size[1])], fill=(0, 90, 255, 70 if pct % 50 else 130), width=1)
        for yy in (4, T + c.size[1] + 4):
            d.text((x - 9, yy + 8), str(pct), fill=(0, 60, 220, 255), font=fs)
            d.line([(x, yy + (30 if yy > T else 26)), (x, yy + (36 if yy > T else 34))], fill=(0, 60, 220, 255), width=2)
    dd = np.arange(np.ceil((d0 - PAD_M) / 5) * 5, d0 + TILE_M + PAD_M + 0.01, 5.0)
    for dep in dd:
        y = Y(dep)
        inside = d0 - 1e-6 <= dep <= d0 + TILE_M + 1e-6
        d.line([(L - 12, y), (L + c.size[0], y)], fill=(230, 0, 0, 80 if inside else 40), width=1)
        d.line([(L - 12, y), (L, y)], fill=(230, 0, 0, 255), width=2)
        d.text((4, y - 10), f"{dep:.0f} m", fill=(200, 0, 0, 255) if inside else (150, 150, 150, 255), font=f)
    for dep in (d0, d0 + TILE_M):  # limits of the interval to be read
        y = Y(dep)
        d.line([(L - 12, y), (L + c.size[0], y)], fill=(0, 150, 0, 200), width=2)
    out = Image.alpha_composite(out.convert("RGBA"), ov).convert("RGB")
    return out


def ink(im, t, d0, xl, xr):
    """Dark-pixel fraction inside the column borders (a blank column has almost none)."""
    ya, yb = np.interp([d0, d0 + TILE_M], t.depth_m, t.y)
    a = np.asarray(im.crop((xl + 8, int(ya), xr - 8, int(yb))).convert("L"))
    return float((a < 110).mean())


def main():
    rows = []
    for sheet in (sys.argv[1:] or G.SHEETS):
        cfg = G.SHEETS[sheet]
        im = G.load(sheet)
        t = pd.read_csv(OUT / "calib" / f"{sheet}_depth_table.csv")
        lo, hi = RANGE[sheet]
        tops = np.arange(lo, hi, TILE_M)
        assert t.depth_m.min() <= tops[0] - PAD_M and t.depth_m.max() >= tops[-1] + TILE_M + PAD_M, (sheet, "table too short")
        cols = track_column(sheet, im, t, tops)
        zoom = min(450.0 / (cfg["col"][1] - cfg["col"][0]), 1480.0 / ((TILE_M + 2 * PAD_M) * cfg["pxm"]))
        dst = OUT / "tiles" / cfg["well"]
        dst.mkdir(parents=True, exist_ok=True)
        for k, d0 in enumerate(tops):
            xl, xr, v = cols[k]
            img = render(sheet, im, t, d0, xl, xr, zoom)
            name = f"{sheet}_{int(d0):04d}-{int(d0 + TILE_M):04d}.png"
            img.save(dst / name)
            rows.append({"well": cfg["well"], "sheet": sheet, "top_m": d0, "base_m": d0 + TILE_M, "tile": f"{cfg['well']}/{name}",
                         "xl": xl, "xr": xr, "border_strength": round(v, 3), "ink": round(ink(im, t, d0, xl, xr), 4),
                         "w": img.size[0], "h": img.size[1]})
        x = pd.DataFrame([r for r in rows if r["sheet"] == sheet])
        print(f"{sheet}: {len(x)} tiles {tops[0]:.0f}-{tops[-1] + TILE_M:.0f} m, column x {x.xl.min()}-{x.xl.max()}, "
              f"width {int((x.xr - x.xl).min())}-{int((x.xr - x.xl).max())}, weakest border {x.border_strength.min():.2f}, zoom {zoom:.2f}")
    idx = OUT / "tiles" / "index.csv"
    new = pd.DataFrame(rows)
    if idx.exists():
        old = pd.read_csv(idx)
        new = pd.concat([old[~old.sheet.isin(new.sheet.unique())], new])
    new.sort_values(["well", "sheet", "top_m"]).to_csv(idx, index=False)


if __name__ == "__main__":
    main()
