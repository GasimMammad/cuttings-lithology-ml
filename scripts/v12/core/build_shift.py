import json,csv,numpy as np
D='/Users/gasimmammadov/sinkite_ml_work_v2/v12/core/'
r=json.load(open(D+'work/shift_results.json'))
prim={'34/8-1':('gr_81_ldt','gr_81_isf'),'34/8-4 S':('gr_84_hyb','gr_84_dil')}
SOD={}
for x in csv.DictReader(open(D+'src/sodir_wellbore_core.csv',encoding='utf-8-sig')):
    if x['wlbName'] in prim: SOD.setdefault(x['wlbName'],{})[int(x['wlbCoreNumber'])]=(float(x['wlbCoreIntervalTop']),float(x['wlbCoreIntervalBottom']))
best={}
for x in r:
    p=x[prim[x['well']][0]]; q=x[prim[x['well']][1]]
    if not p: continue
    k=(x['well'],x['core'])
    if k not in best or p['r']>best[k][0]['r']: best[k]=(p,q,x['page'])
rows=[]
for well in prim:
    est={}
    for c in sorted(SOD[well]):
        b=best.get((well,c))
        if b:
            p,q,pg=b; gap=p['r']-p['second_r']
            conf='high' if p['r']>=0.85 and gap>=0.15 else ('medium' if p['r']>=0.70 and gap>=0.05 else 'low')
            est[c]=(p['shift'],p['r'],p['r0'],p['second_shift'],p['second_r'],q['shift'] if q else None,pg,conf)
    good=[v[0] for v in est.values() if v[7] in('high','medium')]
    for c in sorted(SOD[well]):
        if c in est:
            s,rr,r0,s2,r2,sq,pg,conf=est[c]
            if conf=='low':
                prox=sorted([(abs(k-c),v[0]) for k,v in est.items() if v[7]!='low' and k!=c])[:2]
                fb=float(np.median([v for _,v in prox])) if prox else float(np.median(good))
                rows.append([well,c,round(fb,2),f'FALLBACK median of nearest well-determined cores; own core-gamma match unreliable (best {s} m r={rr}, second {s2} m r={r2}); LOW confidence','low'])
            else:
                rows.append([well,c,s,f'own match: surface core-gamma (GECO CORE GRAPH p{pg}) digitised vs wireline GR ({prim[well][0]}); Pearson r={rr} at best shift, r={r0} at zero shift, runner-up {s2} m r={r2}; cross-check wireline {prim[well][1]} gives {sq} m; smoothing 0.6 m, search +-8 m',conf])
        else:
            nb=sorted([(abs(k-c),v[0]) for k,v in est.items() if v[7]!='low'])[:2]
            fb=float(np.median([v for _,v in nb]))
            rows.append([well,c,round(fb,2),'FALLBACK median of nearest well-determined cores; core gamma curve not digitisable/matchable for this core (no result) ; LOW confidence','low'])
w=csv.writer(open(D+'depth_shift.csv','w',newline=''))
w.writerow(['well','core_no','shift_m','basis','confidence'])
w.writerows(rows)
for r_ in rows: print(r_[0],r_[1],r_[2],r_[4])
