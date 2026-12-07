"""34/8-1 conventional core analysis (GECO, Mar 1986) plug table extraction by 3-source consensus."""
import json,re,os,sys,collections,difflib,pymupdf
from cells import src_tokens,norm_num,crop_ocr
H=os.path.dirname(os.path.abspath(__file__))
PDF='/Volumes/T9/DISKOS_Data/161537853/34_8-1/ROCK_AND_CORE/34_8-1_CORE_CONV_1986-03-31_REPORT_1.PDF'
STEM='34_8-1_CORE_CONV_1986-03-31_REPORT_1'
COLS=[('plug',.057),('depth',.100),('kah',.203),('kelh',.253),('kav',.303),('kelv',.354),('he',.405),('sm',.455),('so',.506),('sw',.556),('gd',.606)]
DESC_X=.64
TOL=.022
def col_of(x):
    best=min(COLS,key=lambda c:abs(c[1]-x))
    return best[0] if abs(best[1]-x)<=TOL else ('desc' if x>=DESC_X-0.012 else None)
NUMRE=re.compile(r'^[<>]?\d+(\.\d+)?$')
def clean(tok,col):
    """returns (value,trunc) or None. trunc=True if garbage trailed the number (a digit may be lost)."""
    t=tok.strip()
    if col=='desc': return (t,False)
    low=t.lower()
    if re.fullmatch(r'[nm][a-z]{1,3}p{1,2}|n[hv]?pp|nmp|npp|nvpp|nhpp|turyp|nypp|nppp',t,re.I): return ('NP:'+low,False)
    m=re.match(r'^[<>]?[0-9OoIl|BS.,·]*[0-9][0-9OoIlB|S.,]*',t)
    if not m: return None
    core=m.group(0); rest=t[len(core):]
    n=norm_num(core); n=re.sub(r'[^0-9.<>]','',n)
    if not NUMRE.match(n): return None
    trunc=bool(rest) and not re.fullmatch(r'[-.\s]*',rest)
    return (n,trunc)
def parse_page(doc,page):
    S=src_tokens(doc,PDF,page,STEM)
    S['vc']=crop_ocr(doc,PDF,page,STEM,[(0.03,0.17),(0.17,0.39),(0.39,0.64),(0.62,1.0)])
    # anchors from depth column tokens of all sources
    ys=[]
    for s,toks in S.items():
        for x,y,t in toks:
            if col_of(x)=='depth' and re.match(r'^\d{3,4}',t.strip()) and y>0.2: ys.append(y)
    ys.sort(); anchors=[]
    for y in ys:
        if anchors and y-anchors[-1][-1]<0.007: anchors[-1].append(y)
        else: anchors.append([y])
    anchors=[sum(a)/len(a) for a in anchors]
    rows=[]
    for ay in anchors:
        row={'y':ay,'cells':{}}
        for s,toks in S.items():
            for x,y,t in toks:
                if abs(y-ay)<0.0085:
                    c=col_of(x)
                    if c: row['cells'].setdefault(c,{}).setdefault(s,[]).append((x,t))
        rows.append(row)
    return rows
def fval(v):
    try: return float(v.lstrip('<>'))
    except: return None
def supports(a,b):
    (va,ta),(vb,tb)=a,b
    if va==vb: return True
    fa,fb=fval(va),fval(vb)
    if fa is not None and fb is not None and fa==fb and va[:1]==vb[:1]: return True
    if ta and fa is not None and vb.startswith(va.rstrip('.')): return True
    if tb and fb is not None and va.startswith(vb.rstrip('.')): return True
    return False
def pick(cands,col):
    vals={}; raw={}
    for s,l in cands.items():
        l=sorted(l)
        raw[s]=' '.join(t for x,t in l)
        if col=='desc': vals[s]=(raw[s],False); continue
        for x,t in l:
            c=clean(t,col)
            if c is not None: vals[s]=c;break
    if not vals: return None,'',raw
    if col=='desc':
        keys=list(vals)
        best=max(keys,key=lambda k:sum(difflib.SequenceMatcher(None,vals[k][0],vals[j][0]).ratio() for j in keys))
        return vals[best][0],'',raw
    items=list(vals.items())
    # candidate values = non-truncated tokens preferred, else truncated
    best=None
    for s,v in items:
        sup=[s2 for s2,v2 in items if supports(v,v2)]
        key=(len(sup),not v[1],len(v[0]))
        if best is None or key>best[0]: best=(key,v,sup)
    key,v,sup=best
    nsup=len(sup); nin=len(items)
    if nin==1: return v[0],'single:'+items[0][0],raw
    if nsup>=3 or (nsup>=2 and nsup==nin): return v[0],'',raw
    if nsup>=2:
        # check unique winner
        ties=[1 for s,v2 in items if len([s3 for s3,v3 in items if supports(v2,v3)])==nsup and not supports(v2,v)]
        return v[0],'conflict' if ties else 'minor_disagree',raw
    return v[0],'conflict',raw
def run():
    doc=pymupdf.open(PDF); out=[]
    for p in range(6,32):
        for r in parse_page(doc,p):
            rec={'page':p,'y':round(r['y'],4)}; fl=[];rawd={}
            for col,cands in r['cells'].items():
                v,f,raw=pick(cands,col); rec[col]=v
                if f: fl.append(f'{col}:{f}')
                rawd[col]=raw
            rec['flags']=fl; rec['raw']=rawd; out.append(rec)
    return out
if __name__=='__main__':
    out=run(); json.dump(out,open(H+'/work_geco1.json','w'))
    print(len(out)); c=collections.Counter()
    for r in out:
        for f in r['flags']: c[f.split(':')[1] if f.split(':')[1]!='single' else 'single']+=1
    print(c); print(sum(1 for r in out if r['flags']))
