"""Column alignment check for the two-column layout proof. For every band of two-column text between full-width items
(figures, tables, boxes, captions), reports the top of the first line in each column and the bottom of the last.
usage: check_columns.py proof.pdf [tolerance_pt]"""
import sys, pymupdf
pdf = sys.argv[1]; tol = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
d = pymupdf.open(pdf); W = d[0].rect.width; mid = W / 2; bad = 0
for pno, p in enumerate(d, 1):
    items = []
    for b in p.get_text("dict")["blocks"]:
        if b["type"] == 1: items.append(("W", b["bbox"][1], b["bbox"][3], "image")); continue
        for l in b["lines"]:
            x0, y0, x1, y1 = l["bbox"]; t = "".join(s["text"] for s in l["spans"]).strip()
            if not t or y0 > p.rect.height - 45: continue            # running footer
            size = max(s["size"] for s in l["spans"])
            # body text sits at 9.35 pt and headings above; captions, boxes, tables and notes are smaller
            kind = "L" if x1 < mid + 2 else "R" if x0 > mid - 2 else "W"
            if kind != "W" and size < 9.0: kind = "W"
            items.append((kind, y0, y1, t[:40]))
    for r in p.get_image_info(): items.append(("W", r["bbox"][1], r["bbox"][3], "image"))
    for g in p.get_drawings():                                  # box backgrounds and table rules
        if g["rect"].width > mid and g["rect"].height > 3: items.append(("W", g["rect"].y0, g["rect"].y1, "box"))
    items.sort(key=lambda z: z[1])
    # bands: maximal runs of L/R lines not overlapped by any W item
    Ws = [(a, b) for k, a, b, _ in items if k == "W"]
    cols = [z for z in items if z[0] != "W" and not any(a - 1 < z[1] < b + 1 for a, b in Ws)]
    bands = []
    for z in cols:
        if bands and not any(bands[-1][-1][2] <= a <= z[1] for a, b in Ws): bands[-1].append(z)
        else: bands.append([z])
    for bd in bands:
        L = [z for z in bd if z[0] == "L"]; Rr = [z for z in bd if z[0] == "R"]
        if not L or not Rr: print(f"p{pno}: one column only at y={bd[0][1]:.0f} ({'L' if L else 'R'}: {bd[0][3]!r})"); continue
        dt = L[0][1] - Rr[0][1]; db = L[-1][2] - Rr[-1][2]
        flag = "  <-- TOP" if abs(dt) > tol else ""
        bad += bool(flag)
        print(f"p{pno}: band y {min(L[0][1],Rr[0][1]):5.0f}-{max(L[-1][2],Rr[-1][2]):5.0f} | top L-R {dt:+5.1f} pt | bottom L-R {db:+6.1f} pt | L {L[0][3]!r} | R {Rr[0][3]!r}{flag}")
print("bands with misaligned tops:", bad)
