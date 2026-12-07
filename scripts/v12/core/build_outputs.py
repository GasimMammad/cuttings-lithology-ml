"""Build core_intervals.csv, core_plugs.csv, core_lith.csv, core_top_check.csv from the extraction work files."""
import csv,json,re,sys
sys.path.insert(0,'.')
D='/Users/gasimmammadov/sinkite_ml_work_v2/v12/core/'
WID={'34/8-1':'34_8-1','34/8-4 S':'34_8-4_S'}
SOD={}
for x in csv.DictReader(open(D+'src/sodir_wellbore_core.csv',encoding='utf-8-sig')):
    if x['wlbName'] in WID: SOD.setdefault(x['wlbName'],{})[int(x['wlbCoreNumber'])]=(float(x['wlbCoreIntervalTop']),float(x['wlbCoreIntervalBottom']),float(x['wlbTotalCoreLength']))
assert len(SOD['34/8-1'])==13 and len(SOD['34/8-4 S'])==17,(len(SOD['34/8-1']),len(SOD['34/8-4 S']))
assert abs(SOD['34/8-1'][1][0]-2768.0)<1e-6 and abs(SOD['34/8-1'][13][1]-3520.6)<1e-6
SH={}
for x in csv.DictReader(open(D+'depth_shift.csv')): SH[(x['well'],int(x['core_no']))]=(float(x['shift_m']),x['confidence'])
def core_of(well,d):
    for c,(t,b,_) in SOD[well].items():
        if t-0.3<=d<=b+0.3: return c
def f(v):
    try: return float(str(v).lstrip('<>'))
    except: return None
def num(v):
    v=None if v is None else str(v)
    if v is None or v.startswith('NP:'): return ''
    if v.startswith('<'): return ''
    return v if f(v) is not None else ''
def note(v):
    v=None if v is None else str(v)
    if v is None: return ''
    if v.startswith('NP:'): return v[3:]
    if v.startswith('<'): return v
    return ''
# ---- load plugs
from corr_geco1 import C as C1,PRINTED_ANOMALY
g1=json.load(open(D+'work_geco1.json'))
for r in g1:
    p=r.get('plug')
    if p in C1:
        for k,v in C1[p].items(): r[k]=v
g2=json.load(open(D+'work_geco2.json'))
C2={('151','kav'):'72.8',('354','kgh'):'0.379',('354','pmh'):'0.394',('354','kah'):'0.516',('354','kelh'):'0.290'}
for r in g2:
    if r.get('plug') in('151','354') :
        for (p,k),v in C2.items():
            if p==r['plug']: r[k]=v
S1='34_8-1_CORE_CONV_1986-03-31_REPORT_1.PDF'; S2='34_8-4_S_CORE_CONV_1991-06-30_REPORT_1.PDF'
rows=[];anch={'34/8-1':{},'34/8-4 S':{}}
def add(well,src,recs,dkey,lk,hk,kvk,pk):
    for r in recs:
        d=f(r.get('depth'))
        if not r.get('plug'):
            if d: anch[well].setdefault(core_of(well,d) or -1,[]).append(d)
            continue
        if d is None: continue
        c=core_of(well,d)
        sh=SH.get((well,c)) if c else None
        flag=[]
        if not c: flag.append('depth outside Sodir core interval')
        if r['flags'] or r.get('corrected'): flag.append('visually checked' if True else '')
        if r['plug'] in PRINTED_ANOMALY and well=='34/8-1': flag.append(PRINTED_ANOMALY[r['plug']])
        kh,kv,he=num(r.get(lk)),num(r.get(kvk)),num(r.get(pk))
        nt=';'.join(x for x in [('kh:'+note(r.get(lk))) if note(r.get(lk)) else '',('kv:'+note(r.get(kvk))) if note(r.get(kvk)) else '',('por:'+note(r.get(pk))) if note(r.get(pk)) else ''] if x)
        rows.append(dict(well=WID[well],core_no=c or '',sample_id=r['plug'],depth_m=d,depth_core_m=d,depth_log_m=round(d+sh[0],2) if sh else '',shift_confidence=sh[1] if sh else '',
          porosity=he,porosity_pct=he,permeability=kh,kh_md=kh,kv_md=kv,grain_density=num(r.get('gd')),
          lithology_note=(r.get('desc') or '').strip(),not_measured_codes=nt,ocr_flag='; '.join(x for x in flag if x),source_file=src,page=r['page']))
add('34/8-1',S1,g1,'depth','kelh','kelh','kelv','he')
add('34/8-4 S',S2,g2,'depth','kelh','kelh','kelv','he')
cols=['well','core_no','sample_id','depth_m','depth_core_m','depth_log_m','shift_confidence','porosity','porosity_pct','permeability','kh_md','kv_md','grain_density','lithology_note','not_measured_codes','ocr_flag','source_file','page']
rows.sort(key=lambda r:(r['well'],r['depth_core_m']))
w=csv.DictWriter(open(D+'core_plugs.csv','w',newline=''),fieldnames=cols); w.writeheader(); w.writerows(rows)
from collections import Counter
cn=Counter((r['well'],r['core_no']) for r in rows); print('plugs per well',Counter(r['well'] for r in rows)); print(sorted(cn.items(),key=lambda a:(a[0][0],a[0][1] if a[0][1]!='' else 0)))
# ---- intervals
out=[]
for well in SOD:
    for c,(t,b,tot) in sorted(SOD[well].items()):
        a=anch[well].get(c,[])
        rt,rb=(min(a),max(a)) if len(a)>=2 else (None,None)
        if rt is not None and not (0.5*(b-t)<=rb-rt<=(b-t)+0.5): rt=rb=None
        rec=round(rb-rt,2) if rt is not None else ''
        out.append([WID[well],c,t,b,rec,'driller (core depth, MD RKB)',f'Sodir wellbore_core (top/base cut, {tot} m total cut); recovered = first-to-last printed depth in {S1 if well=="34/8-1" else S2} (logged interval {rt}-{rb})' if rt is not None else 'Sodir wellbore_core; recovered length not reliably read from report OCR (left blank)'])
w=csv.writer(open(D+'core_intervals.csv','w',newline='')); w.writerow(['well','core_no','top_m','base_m','recovered_m','depth_reference','source']); w.writerows(out)
print(len(out))
# ---- lithology (core descriptions only)
SED='34_8-1_SED_REPORT_1.PDF'; ENC='34_8-4_S_CORE_DESC_1991-09-30_REPORT_1_ENCL_1.PDF'
L=[]
def s81(top,bot,raw,cls,pg): L.append(['34_8-1','',top,bot,raw,cls,SED,pg])
s81(2965.0,2980.0,'lowermost Rannoch Fm: laminated silt/shale, high shale content, Polykladichnus association, pyrite abundant','other',8)
s81(2900.5,2965.0,'Rannoch Fm upper part: sand dominated; hummocky cross-stratified very fine/fine sand, cleaner fine quartz sand above 2950.5','sandstone',8)
s81(2851.0,2900.5,'Etive Fm: fairly clean quartz sand, medium/coarse, trough cross-stratified, fining-upward beds','sandstone',9)
s81(2830.0,2851.0,'Ness Fm: alternating shaly and sandy intervals; thin coarsening-up sands, shale beds laminated','other',11)
s81(2806.0,2830.0,'Tarbert Fm Unit I: four coarsening-upward sequences, shaly bases (laminated/ripples), sandy tops very fine to medium','other',12)
s81(2767.0,2806.0,'Tarbert Fm Unit II: shaly in lower part, grades within few metres into fairly homogeneous fine grained sandstone','sandstone',12)
def s84(c,top,bot,raw,cls,pg=None): L.append(['34_8-4_S',c,top,bot,raw,cls,ENC,1])
U='unrecovered'
T=[ (1,3005.0,3014.4,'Sandstone (stippled), sandstone and mudstone intraclasts, cross/parallel lamination','sandstone'),
 (1,3014.4,3019.67,'mature caliche; grey to red mudstone, roots','mudstone'),
 (2,3067.0,3081.5,'Sandstone, laminated/cross-stratified','sandstone'),
 (2,3081.5,3084.6,'Mudstone/siltstone with roots (TAEN, ROOTS)','mudstone'),
 (3,3096.0,3102.1,'Sandstone, cross-bedded','sandstone'),
 (3,3102.1,3110.4,'PALEOSOL, vertical increase in nodule density; rubble','mudstone'),
 (3,3110.4,3122.77,'Sandstone, laminated and cross-stratified','sandstone'),
 (4,3123.5,3126.3,'Sandstone, cross-stratified','sandstone'),
 (4,3126.3,3128.4,'mature calcrete; mudstone with roots','other'),
 (4,3128.4,3138.4,'Sandstone, massive; water-escape ? rubble','sandstone'),
 (4,3138.4,3142.6,'Mudstone with caliche nodules/roots (calcrete)','mudstone'),
 (5,3176.0,3179.4,'Sandstone, cross-stratified','sandstone'),
 (5,3179.4,3188.8,'Mudstone, rhizocretions, red/grey, TAENIDIUM, ROOTS','mudstone'),
 (6,3190.0,3195.6,'Mudstone (caliche nodules, rhizocretions) with thin siltstone at top','mudstone'),
 (6,3195.6,3207.55,'Sandstone, cross-stratified','sandstone'),
 (7,3208.0,3210.3,'Sandstone','sandstone'),
 (7,3210.3,3214.2,'Mudstone grey/red, caliche nodules','mudstone'),
 (7,3214.2,3223.3,'Sandstone, laminated/cross-stratified','sandstone'),
 (7,3223.3,3224.8,'light grey mudstone','mudstone'),
 (7,3224.8,3229.7,'Sandstone, whitish clay matrix','sandstone'),
 (7,3229.7,3235.7,'Mudstone colour 5YR (dark reddish brown), rhizocretion','mudstone'),
 (8,3255.0,3265.7,'Sandstone, laminated/cross-stratified, mica','sandstone'),
 (8,3265.7,3270.4,'Mudstone with rhizocretions (red/grey)','mudstone'),
 (9,3276.0,3277.5,'Sandstone','sandstone'),
 (9,3277.5,3285.21,'Mudstone with caliche nodules and colour mottling','mudstone'),
 (10,3292.0,3293.8,'conglomerate / carbonate-cemented bed (lag)','other'),
 (10,3293.8,3301.2,'massive sst., moderate sorting; extraclasts','sandstone'),
 (10,3301.2,3301.8,'carbonate-cemented bed','other'),
 (10,3301.8,3305.0,'caliche-bed; mudstone, red/grey','mudstone'),
 (10,3305.0,3317.69,'Sandstone, trough cross-stratified; rubble','sandstone'),
 (11,3319.0,3326.5,'Sandstone; pause-plane; laminated','sandstone'),
 (11,3326.5,3332.4,'Mudstone/siltstone with rhizocretions (caliche nodules)','mudstone'),
 (12,3333.0,3347.9,'Sandstone with clay-filled rootcasts; massive sst.; well-laminated sequence','sandstone'),
 (12,3347.9,3351.0,'Mudstone/silty sandstone with rhizocretions; whitish clay matrix','mudstone'),
 (12,3351.0,3358.55,'Sandstone, poor sorting','sandstone'),
 (13,3385.0,3402.1,'Sandstone; large rhizocretions (pause plane); laminated','sandstone'),
 (13,3402.1,3402.5,'conglomeratic lag','other'),
 (13,3402.5,3408.6,'Mudstone, rhizocretions; mudstone colours 2.5 Y 3/4, 7.5 YR 4/10; Taenidium burrows','mudstone'),
 (13,3408.6,3412.0,'Sandstone','sandstone'),
 (14,3412.0,3414.0,'Sandstone','sandstone'),
 (14,3414.0,3419.4,'Mudstone/siltstone with rhizocretions','mudstone'),
 (14,3419.4,3438.82,'massive sst.; numerous carbonaceous drapes; rubble','sandstone'),
 (15,3439.0,3442.8,'Sandstone; Taenidium / Planolites trace fossils','sandstone'),
 (15,3442.8,3446.8,'Mudstone, rhizocretions','mudstone'),
 (15,3446.8,3448.8,'Sandstone','sandstone'),
 (15,3448.8,3451.3,'Mudstone, red/grey','mudstone'),
 (15,3451.3,3457.0,'Sandstone, laminated','sandstone'),
 (15,3457.0,3458.3,'carbonate-cemented bed (limestone symbol)','other'),
 (15,3458.3,3460.3,'Sandstone; twigs','sandstone'),
 (15,3460.3,3465.55,'Mudstone, rhizocretions; mudstone colours 5 YR 3/2, 10 R 3/3, 2.5 YR 3/2','mudstone'),
 (16,3466.0,3470.3,'Sandstone, cross-stratified','sandstone'),
 (16,3470.3,3483.46,'Mudstone, brick red (10 R 3/3) / grey (5 Y 5/1), caliche nodules, colour mottling, varves at base (2.5 Y 4/10 dark grey)','mudstone'),
 (17,4044.0,4071.5,'Greenish grey fine-gr. sst., well-sorted and completely massive; red oxidation spots','sandstone')]
for c,t,b,raw,cl in T: s84(c,t,b,raw,cl)
# unrecovered rows between cores in same log (X-marked "no core") are not rows: only cored intervals listed
w=csv.writer(open(D+'core_lith.csv','w',newline='')); w.writerow(['well','core_no','top_m','bottom_m','lith_raw','class','source_file','page']); w.writerows(L)
print('lith rows',Counter(r[0] for r in L))
# ---- top check
tc=[['well','core_no','described_top_m','sodir_top_m','diff_m','note']]
for c,(t,b,_) in sorted(SOD['34/8-1'].items()): tc.append(['34_8-1',c,'',t,'','SED report gives formation-scale units only; no per-core described tops (graphic core log Encl.1 not on DISKOS) - check NOT possible'])
tops={}
for r in L:
    if r[0]=='34_8-4_S': tops[r[1]]=min(tops.get(r[1],1e9),r[2])
fails=[]
for c,(t,b,_) in sorted(SOD['34/8-4 S'].items()):
    d=round(tops[c]-t,2); tc.append(['34_8-4_S',c,tops[c],t,d,'top read from printed depth label at core top on ENCL_1 core log'])
    if abs(d)>0.5: fails.append(c)
csv.writer(open(D+'core_top_check.csv','w',newline='')).writerows(tc)
print('top check fails',fails)
