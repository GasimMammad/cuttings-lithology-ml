"""List the text on each side of every page turn in the two-column proof: the last body line of a page and the first of
the next. usage: page_turns.py proof.pdf"""
import sys, pymupdf
d = pymupdf.open(sys.argv[1]); mid = d[0].rect.width / 2
def body(p):
    L = []
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sz = max(s['size'] for s in l['spans']); x0, y0, x1, y1 = l['bbox']
            if 9 < sz < 13.5 and y0 < p.rect.height - 45 and (x1 < mid + 2 or x0 > mid - 2):
                L.append((0 if x1 < mid + 2 else 1, y0, ''.join(s['text'] for s in l['spans'])))
    return sorted(L)
for i in range(len(d) - 1):
    a, b = body(d[i]), body(d[i + 1])
    if a and b: print(f'p{i + 1}→p{i + 2}:  …{a[-1][2][-45:]!r}  |  {b[0][2][:45]!r}…')
