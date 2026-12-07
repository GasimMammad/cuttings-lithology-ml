import json,re
o=json.load(open('work_geco1_fixed.json'))
rows=[r for r in o if (r.get('plug') or '').isdigit()]
print(len(rows),'plugs; ',rows[0]['plug'],rows[-1]['plug'])
nums=[int(r['plug']) for r in rows]
miss=[n for n in range(1,max(nums)+1) if n not in nums]; dup=[n for n in set(nums) if nums.count(n)>1]
print('missing',miss,'dup',dup)
def f(v):
    try: return float(v.lstrip('<>'))
    except: return None
prev=0;iss=[]
for r in rows:
    pr=[]
    d=f(r.get('depth') or '')
    if d is None or d<prev or d-prev>3: pr.append(f'depth {r.get("depth")} prev {prev}')
    if d: prev=d
    for a,k in (('kah','kelh'),('kav','kelv')):
        x,y=f(r.get(a) or ''),f(r.get(k) or '')
        if x is not None and y is not None and not (0.45<=y/x<=1.03): pr.append(f'{a}/{k} {r.get(a)} {r.get(k)}')
        if (x is None)!=(y is None) and not (str(r.get(a)).startswith('NP') or str(r.get(k)).startswith('NP')): pr.append(f'{a}/{k} one missing {r.get(a)} {r.get(k)}')
    he=f(r.get('he') or '')
    if he is None or not (0<he<45): pr.append(f'he {r.get("he")}')
    g=f(r.get('gd') or '')
    if g is None or not (2.4<g<3.1): pr.append(f'gd {r.get("gd")}')
    if r['flags']: pr.append('flags '+','.join(r['flags']))
    if pr: iss.append((r['page'],r['plug'],r.get('depth'),pr))
print(len(iss))
json.dump(iss,open('work_geco1_issues.json','w'))
for i in iss[:60]: print(i)
