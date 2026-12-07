"""Which sands >= 20 m were not testable in sand_audit.py, and why. Read only."""
import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sand_audit.py")).read().split("T = run();")[0]
__file__ = os.path.abspath(__file__); exec(src)
n = 0
for w, (D, V, Z, b) in cache.items():
    B = bodies(D, V, Z)
    print(w, "zones", [(z["name"], z["range"]) for z in C.LABEL_ZONES[w]])
    for t, u, z in B:
        if u - t < 20: continue
        n += 1; i, f = masks(b, B, t, u, 2, 80); fl = ((b.d >= t - 80) & (b.d < t)) | ((b.a > u) & (b.a <= u + 80))
        print("   %.0f-%.0f (%.0f m) inside %d flank %d %s| bags within 80 m %d, with Vsh>0.6 %d" % (t, u, u - t, i.sum(), f.sum(), "" if i.sum() >= 3 and f.sum() >= 3 else "UNTESTABLE ", fl.sum(), (fl & (b.v > .6)).sum()))
print("sands >= 20 m:", n)
