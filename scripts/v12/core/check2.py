import json,re,sys,collections
o=json.load(open('work_geco2.json'))
def f(v):
    try: return float(str(v).lstrip('<>'))
    except: return None
rows=[r for r in o if r.get('plug') and re.match(r'^\d+[AB]?$',r['plug'] or '')]
print(len(o),'rows',len(rows),'with plug')
anc=[r for r in o if not r.get('plug')]
print('anchors w/o plug',len(anc),[ (r['page'],r.get('depth')) for r in anc][:60])
prev=0;iss=[]
for r in o:
    pr=[]
    if not r.get('plug'): continue
    d=f(r.get('depth'))
    if d is None or d<prev or d-prev>3: pr.append(f'depth {r.get("depth")} prev {prev}')
    if d and (d>=prev or True): prev=d if d else prev
    for a,k in (('kah','kelh'),('kav','kelv')):
        x,y=f(r.get(a)),f(r.get(k))
        if x is not None and y is not None and not (0.45<=y/x<=1.03): pr.append(f'{a}/{k} {r.get(a)} {r.get(k)}')
    he=f(r.get('he'))
    g=f(r.get('gd'))
    if g is not None and not (2.4<g<3.1): pr.append(f'gd {r.get("gd")}')
    if he is None or he>45: pr.append(f'he {r.get("he")}')
    fl=[x for x in r['flags'] if x.split(':')[0] in ('plug','depth','kah','kelh','kav','kelv','he','gd')]
    if fl: pr.append('flags '+','.join(fl))
    if pr: iss.append((r['page'],r['plug'],r.get('depth'),pr))
print(len(iss))
json.dump(iss,open('work_geco2_issues.json','w'))
