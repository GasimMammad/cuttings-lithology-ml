"""Contact sheet: bags well inside wireline sands (EA feasibility). Reads photographs only; writes one JPEG to the scratchpad."""
import sys, pandas as pd
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
idx = pd.read_csv("/Users/gasimmammadov/sinkite_ml_work_v2/02_index.csv"); idx = idx[idx.processing == "standard"]
S = [("24_9-3", 1207, 1264), ("24_9-4", 1216, 1243), ("34_7-4", 1629, 1674), ("34_7-9", 1450, 1511), ("34_7-9", 1036, 1077), ("34_7-4", 1082, 1115), ("34_7-6", 1227, 1280), ("34_7-6", 1378, 1419)]
T = 260; sheet = Image.new("RGB", (T * 5 + 130, T * len(S)), "white"); dr = ImageDraw.Draw(sheet)
for r, (w, t, u) in enumerate(S):
    g = idx[(idx.well == w) & (idx.depth_m - 8 >= t - 2) & (idx.depth_m <= u)].sort_values("depth_m").head(5)
    dr.text((4, r * T + 100), f"{w}\n{t}-{u}", fill="black")
    for c, (p, d) in enumerate(zip(g.path, g.depth_m)):
        im = Image.open(p); im = im.crop((1600, 600, 4400, 3400)).resize((T - 4, T - 4)); sheet.paste(im, (130 + c * T, r * T)); dr.text((136 + c * T, r * T + 4), str(d), fill="red")
sheet.save(sys.argv[1], quality=85)
