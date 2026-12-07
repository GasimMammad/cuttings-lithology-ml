"""Shared style v4 (Dec 2026): one role = one colour AND one shape in every figure.
network = VERM circle (text #A84A00); simple colour/texture = BLUE diamond; measured or logged = #111111 square;
reference/neutral = #6B7580; sand = #F3DFA2. No green. Frames 0.5 pt, measured line 0.7, predicted 0.9-1.1. Min text 7 pt.
Panel letters bold 9 pt via letter(); panel message 8 pt bold beside the letter via msg()."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[1]
SRC = Path(__file__).resolve().parent
DATA = SRC / "data"
REPO = Path.home() / "Projects/cuttings-lithology-ml-v2"
RES = REPO / "results"
WORK = Path.home() / "sinkite_ml_work_v2"
T9 = Path("/Volumes/T9/GasimMammadov_MasterProject2026")
MM = 1 / 25.4

# Okabe-Ito. One colour and one marker per role, in every figure.
BLACK, VERM, SKY, BLUE, GREEN, ORANGE, YELLOW, PURPLE = "#000000", "#D55E00", "#56B4E9", "#0072B2", "#009E73", "#E69F00", "#F0E442", "#CC79A7"
PHOTO, COLOUR, XRF = VERM, BLUE, "#111111"          # photo model / colour only / measured chemistry
GREY, LIGHT, MID = "#6b6b6b", "#d9d9d9", "#9a9a9a"
TWINS = ("34_8-3", "34_8-3_A")

plt.rcParams.update({
    "font.family": "Arial", "font.size": 7.5, "axes.labelsize": 7.5, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 2.2, "ytick.major.size": 2.2,
    "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42, "ps.fonttype": 42, "mathtext.default": "regular",
    "axes.labelpad": 2.5, "xtick.major.pad": 2, "ytick.major.pad": 2, "lines.solid_capstyle": "round", "legend.frameon": False,
    "hatch.linewidth": 0.5})


def name(w):
    """34_8-3_A -> 34/8-3 A"""
    return w.replace("_", "/", 1).replace("_", " ")


def r2(v):
    """Signed, two decimals, halves away from zero, true minus sign."""
    s = np.floor(abs(v) * 100 + 0.5) / 100
    return ("−" if v < 0 and s > 0 else "+") + f"{s:.2f}"


def figure(w, h):
    return plt.figure(figsize=(w * MM, h * MM))


def axes(fig, x, y, w, h, **k):
    """Axes placed in mm from the lower left corner of the figure."""
    W, H = fig.get_size_inches() / MM
    return fig.add_axes([x / W, y / H, w / W, h / H], **k)


def letter(fig, x, y, s):
    W, H = fig.get_size_inches() / MM
    fig.text(x / W, y / H, s, fontsize=9, fontweight="bold", ha="left", va="top")


def check(fig, stem):
    fig.canvas.draw()
    rd = fig.canvas.get_renderer()
    W, H = fig.canvas.get_width_height()
    items = []
    for t in fig.findobj(matplotlib.text.Text):
        if not t.get_visible() or not t.get_text().strip():
            continue
        ax = t.axes
        if ax is not None and not ax.get_visible():
            continue
        b = t.get_window_extent(rd)
        items.append((t, b))
        if t.get_fontsize() < 7:
            print(f"  {stem}: SMALL TEXT {t.get_fontsize()} '{t.get_text()}'")
        if b.x0 < -0.5 or b.y0 < -0.5 or b.x1 > W + 0.5 or b.y1 > H + 0.5:
            # tick labels outside the axis limits are not drawn
            print(f"  {stem}: OFF CANVAS '{t.get_text()!r}'", [round(v) for v in (b.x0, b.y0, b.x1, b.y1)], (W, H))
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i][1], items[j][1]
            ox, oy = min(a.x1, b.x1) - max(a.x0, b.x0), min(a.y1, b.y1) - max(a.y0, b.y0)
            if ox > 1.0 and oy > 2.0:
                print(f"  {stem}: TEXT OVERLAP '{items[i][0].get_text()!r}' / '{items[j][0].get_text()!r}'")


def save(fig, stem, tiff=False):
    check(fig, stem)
    for ext in ("pdf", "eps"):
        fig.savefig(OUT / f"{stem}.{ext}", dpi=600)
    fig.savefig(OUT / f"{stem}.png", dpi=600)
    if tiff:
        im = Image.open(OUT / f"{stem}.png").convert("RGB")
        im.save(OUT / f"{stem}.tif", dpi=(600, 600), compression="tiff_lzw")
    w, h = fig.get_size_inches() / MM
    print(f"{stem}: {w:.1f} x {h:.1f} mm saved")
    plt.close(fig)


PTEXT, REF, SANDC = "#A84A00", "#6B7580", "#F3DFA2"
MK = {"photo": "o", "colour": "D", "xrf": "s"}
import os as _os
OUT4 = OUT / _os.environ.get("FIGVER", "v5")
OUT4.mkdir(exist_ok=True)


def msg(fig, x, y, t, **k):
    """Panel message (bold 8 pt) at x, y in mm, baseline."""
    w, h = fig.get_size_inches() / MM
    fig.text(x / w, y / h, t, fontsize=8, fontweight="bold", ha="left", va="baseline", color="#111111", **k)


def save4(fig, stem, tiff=False, eps=True):
    """Save to figures/v4: PDF always, EPS unless bitmap-heavy, PNG 600 dpi proof, TIFF 600 dpi for bitmap figures."""
    check(fig, stem)
    fig.savefig(OUT4 / f"{stem}.pdf", dpi=600)
    if eps:
        fig.savefig(OUT4 / f"{stem}.eps", dpi=600)
    fig.savefig(OUT4 / f"{stem}.png", dpi=600)
    if tiff:
        im = Image.open(OUT4 / f"{stem}.png").convert("RGB")
        im.save(OUT4 / f"{stem}.tif", dpi=(600, 600), compression="tiff_lzw")
    w, h = fig.get_size_inches() / MM
    print(f"{stem}: {w:.1f} x {h:.1f} mm saved to v5")
    plt.close(fig)
