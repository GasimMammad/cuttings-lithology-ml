"""v11 photo-only extraction for the blind wells 34_8-1 and 34_8-4_S (reads NO XRF).
Same geometry and models as scripts 26 (tiles), 27 (ResNet-50 RGB, mean of 16 tiles) and 28 (15 engineered features),
imported from the repository unchanged. A reproduction check re-extracts 12 old photos and compares with the stored values.
Outputs in ~/sinkite_ml_work_v2/v11/features/: meta.csv, resnet50_rgb.npy, eng_tiles.csv, repro_check.txt
Run:  cd ~/Projects/cuttings-lithology-ml-v2/scripts && ../.venv/bin/python ~/sinkite_ml_work_v2/v11/extract_v11.py [embed|eng|repro]"""
import sys, os, time, re
from pathlib import Path
from importlib import import_module
import numpy as np, pandas as pd, torch
from PIL import Image
from torch.utils.data import DataLoader
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
import config as C
from features import FEATURE_NAMES, features_for_patch
P4 = import_module("04_prepare_patches"); E27 = import_module("27_v2_embed")
Image.MAX_IMAGE_PIXELS = None
OUT = Path.home() / "sinkite_ml_work_v2/v11/features"; OUT.mkdir(parents=True, exist_ok=True)
PDIR = Path.home() / "sinkite_ml_data_v2/patches_v11"
SRC = {"34_8-1": Path("/Volumes/T9/DISKOS_Data/536649279/34_8-1/DRILLING"), "34_8-4_S": Path("/Volumes/T9/DISKOS_Data/197058980/34_8-4_S/DRILLING")}
TILES = [f"r{j}c{i}" for j in range(4) for i in range(4)]


def photo_table():
    rows = []
    for w, d in SRC.items():
        for p in sorted(d.glob(f"{w}_CUTTINGS_PHOTO_M_*_W_1.JPG")):
            m = re.search(r"_M_(\d+)_W_1", p.name); rows.append(dict(well=w, depth_m=int(m.group(1)) / 100, path=str(p), stem=p.stem))
    return pd.DataFrame(rows).sort_values(["well", "depth_m"]).reset_index(drop=True)


def cut(df):
    xs, ys = P4.tile_origins(); paths = []
    for k, r in enumerate(df.itertuples()):
        wd = PDIR / r.well; wd.mkdir(parents=True, exist_ok=True); im = None
        for j, y in enumerate(ys):
            for i, x in enumerate(xs):
                out = wd / f"{r.stem}__r{j}c{i}.jpg"; paths.append(str(out))
                if not out.exists():
                    if im is None:
                        im = Image.open(r.path); im.load(); sx, sy = im.size[0] / 6000.0, im.size[1] / 4000.0
                    box = (round(x * sx), round(y * sy), round((x + P4.TILE) * sx), round((y + P4.TILE) * sy))
                    im.crop(box).resize((C.PATCH_SIZE, C.PATCH_SIZE), Image.LANCZOS).save(out, quality=92)
        if k % 100 == 0: print("tiles", k, len(df), flush=True)
    return paths


def embed(paths):
    dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    net = __import__("torchvision").models.resnet50(weights=__import__("torchvision").models.ResNet50_Weights.IMAGENET1K_V2); net.fc = torch.nn.Identity(); net = net.eval().to(dev)
    dl = DataLoader(E27.Tiles(paths, False), batch_size=128, num_workers=4); emb = np.zeros((len(paths), 2048), np.float32)
    with torch.no_grad():
        for b, (x, i) in enumerate(dl): emb[i.numpy()] = net(x.to(dev)).cpu().numpy()
    return emb.reshape(-1, 16, 2048).mean(axis=1)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "embed"
    df = photo_table(); print(df.groupby("well").size().to_dict())
    if what == "embed":
        paths = cut(df); df.drop(columns="path").to_csv(OUT / "meta.csv", index=False)
        t0 = time.time(); np.save(OUT / "resnet50_rgb.npy", embed(paths)); print("embedded", time.time() - t0, "s")
    elif what == "eng":
        rows = []
        for k, r in enumerate(df.itertuples()):
            for t in TILES:
                f = features_for_patch(str(PDIR / r.well / f"{r.stem}__{t}.jpg")); rows.append(dict(well=r.well, depth_m=r.depth_m, tile=t, **f))
            if k % 50 == 0: print("eng", k, len(df), flush=True); pd.DataFrame(rows).to_csv(OUT / "eng_tiles.csv", index=False)
        pd.DataFrame(rows).to_csv(OUT / "eng_tiles.csv", index=False); print("eng done")
    elif what == "repro":
        meta = pd.read_csv(C.WORK_DIR / "embeddings/meta.csv"); old = np.load(C.WORK_DIR / "embeddings/resnet50_rgb.npy")
        pick = meta[meta.well == "34_8-3"].iloc[::20][:20]
        paths = [str(C.PATCH_DIR / r.well / f"{r.stem}__{t}.jpg") for r in pick.itertuples() for t in TILES]
        new = embed(paths); ref = old[pick.index.values]
        cos = (new * ref).sum(1) / np.linalg.norm(new, axis=1) / np.linalg.norm(ref, axis=1)
        f = pd.read_csv(C.WORK_DIR / "28_features.csv"); r0 = pick.iloc[0]; t = f[(f.well == r0.well) & (f.depth_m == r0.depth_m) & (f.tile == "r1c1")]
        g = features_for_patch(str(C.PATCH_DIR / r0.well / f"{r0.stem}__r1c1.jpg"))
        msg = f"embedding cosine to stored, 20 old 34_8-3 photos: min {cos.min():.6f}, max abs diff {np.abs(new - ref).max():.2e}\nengineered r1c1 {r0.depth_m}: max abs diff {max(abs(g[c] - t[c].iloc[0]) for c in FEATURE_NAMES):.2e}"
        print(msg); open(OUT / "repro_check.txt", "w").write(msg)
