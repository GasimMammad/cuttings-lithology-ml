"""Copy the v10 figure set to figures/v10/final as Figure1..9 (TIFF 600 dpi LZW, PDF, PNG 600, PNG 300) and write MANIFEST_v10.md with SHA-256."""
import hashlib, shutil
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
V = Path(__file__).resolve().parents[1] / "v10"; F = V / "final"; F.mkdir(exist_ok=True)
MAP = {1: ("Fig_same_gamma_ray", "F2v5.py"), 2: ("Fig_wells_and_archive", "F1v10.py"), 3: ("Fig_fourteen_sands", "F3v10.py"), 4: ("Fig_ten_wells_teach", "F4v9.py"),
       5: ("Fig_remove_the_trend", "F5v8.py"), 6: ("Fig_boldest_calls", "F6v10.py"), 7: ("Fig_bright_pixel_share", "F7v10.py"), 8: ("Fig_geologists_log", "F8v8.py"),
       9: ("Fig_two_new_wells", "F9v10.py (data: F9_data.py, project venv)")}
rows = ["# Figure set v10 (7 Dec 2026), for manuscript v10", "", "Regenerated with `FIGVER=v10` after the v10 image review (review/IMG_v10_check.md): Figure 2 (F1v10: UK/NO labels clear of the boundary), 3 (F3v10: candidate wording), 6 (F6v10: Si/Al axis label), 7 (F7v10: edge text) and 9 (F9v10: block-bootstrap intervals, off-scale arrows). Figures 1, 4, 5 and 8 copied unchanged from v9.",
        "Upload these files only; `figures/v5/` to `v9/` are superseded.", "", "| Figure | Stem | Script | Size (mm) | TIFF SHA-256 |", "|---|---|---|---|---|"]
for n, (stem, scr) in MAP.items():
    im = Image.open(V / f"{stem}.png").convert("RGB")
    im.save(F / f"Figure{n}.tif", dpi=(600, 600), compression="tiff_lzw"); shutil.copy(V / f"{stem}.pdf", F / f"Figure{n}.pdf"); shutil.copy(V / f"{stem}.png", F / f"Figure{n}.png")
    im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS).save(F / f"Figure{n}_300.png", dpi=(300, 300))
    h = hashlib.sha256((F / f"Figure{n}.tif").read_bytes()).hexdigest()
    rows.append(f"| {n} | {stem} | {scr} | {im.size[0] / 600 * 25.4:.0f} × {im.size[1] / 600 * 25.4:.0f} | `{h}` |")
(F / "MANIFEST_v10.md").write_text("\n".join(rows) + "\n"); print("\n".join(rows))
