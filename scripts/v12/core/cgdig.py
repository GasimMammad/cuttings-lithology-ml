"""Digitise the core-gamma (total) curve from GECO CORE GRAPH pages and compare with wireline GR.
Depth axis: gridline <-> depth label printed just above it (verified on core tops)."""
import pymupdf,numpy as np,subprocess,json,os,re
H=os.path.dirname(os.path.abspath(__file__)); T='/private/tmp/claude-501/s/964221347074/scratchpad/im'
def render(pdf,page,px=6000):
    d=pymupdf.open(pdf); pg=d[page-1]; z=px/max(pg.rect.width,pg.rect.height)
    pm=pg.get_pixmap(matrix=pymupdf.Matrix(z,z),colorspace=pymupdf.csGRAY)
    return np.frombuffer(pm.samples,dtype=np.uint8).reshape(pm.height,pm.width).copy()
def gridlines(img,x0f,x1f,thr=110,minfrac=0.55):
    Hh,W=img.shape; x0,x1=int(W*x0f),int(W*x1f)
    frac=(img[:,x0:x1]<thr).mean(1)
    ys=np.nonzero(frac>minfrac)[0]; g=[]
    for y in ys:
        if g and y-g[-1][-1]<=3: g[-1].append(y)
        else: g.append([y])
    return [(float(np.mean(a)),len(a)) for a in g]
def labels(img,xl0,xl1,tag,chunk=700,upscale=1):
    from PIL import Image
    Hh,W=img.shape; out=[]
    for y0 in range(0,Hh,chunk):
        y1=min(Hh,y0+chunk+100)
        p=f'{T}/lab_{tag}_{os.getpid()}.png'
        Image.fromarray(img[y0:y1,int(W*xl0):int(W*xl1)]).save(p)
        r=json.loads(subprocess.run([H+'/ocrbox',p],capture_output=True,text=True).stdout.strip().split('\n')[0]); os.remove(p)
        for t,c,x,y,w,h in r['obs']:
            m=re.fullmatch(r'\s*(\d{4})\s*',t)
            if m: out.append((int(m.group(1)),y0+(y+h/2)*(y1-y0)))
    # dedupe by value+close y
    out.sort(key=lambda a:a[1]); ded=[]
    for v,y in out:
        if ded and ded[-1][0]==v and abs(ded[-1][1]-y)<60: continue
        ded.append((v,y))
    return ded
def fit_depth(grid,labs,maxoff=0.02,tol=0.25):
    """Piecewise depth axis: returns (b, segments[(a,ylo,yhi,n)]) ; depth=a+b*y. Pages skip blank depth intervals, so offsets are grouped."""
    Hh=6000
    gy=np.array([g for g,w in grid])
    if len(gy)<4: return None
    dg=np.diff(gy); dg=dg[(dg>100)&(dg<180)]
    if len(dg)<3: return None
    b=3.0/np.median(dg)
    pairs=[]
    for v,yc in labs:
        below=[g for g in gy if g>=yc-5 and g-yc<maxoff*Hh]
        if below: pairs.append((min(below),v))
    if len(pairs)<3: return None
    pairs.sort()
    off=[(y,v-b*y) for y,v in pairs]
    groups=[]
    for y,o in off:
        for gp in groups:
            if abs(np.median([q for _,q in gp])-o)<tol: gp.append((y,o)); break
        else: groups.append([(y,o)])
    groups=[g for g in groups if len(g)>=3]
    if not groups: return None
    segs=[]
    for gp in groups:
        ys=[y for y,_ in gp]; segs.append([float(np.median([o for _,o in gp])),min(ys),max(ys),len(gp)])
    segs.sort(key=lambda t:t[1])
    # extend segment boundaries to midpoints
    for i,sg in enumerate(segs):
        lo=-1e9 if i==0 else (segs[i-1][2]+sg[1])/2
        hi=1e9 if i==len(segs)-1 else (sg[2]+segs[i+1][1])/2
        sg[1],sg[2]=lo,hi
    return b,segs
def depth_of(y,fit):
    b,segs=fit
    out=np.full(len(y),np.nan)
    for a,lo,hi,n in segs:
        m=(y>=lo)&(y<hi); out[m]=a+b*y[m]
    return out
def curve(img,x0f,x1f,grid,thr=110,margin=0.04):
    Hh,W=img.shape; x0,x1=int(W*(x0f+(x1f-x0f)*margin)),int(W*(x1f-(x1f-x0f)*margin))
    sub=img[:,x0:x1]<thr; wc=x1-x0
    gy=set()
    for g,w in grid:
        for k in range(int(g-w/2-3),int(g+w/2+4)): gy.add(k)
    ys=[];xs=[]
    for y in range(Hh):
        if y in gy: continue
        n=sub[y].sum()
        if n==0 or n>0.5*wc: continue
        ys.append(y); xs.append(float(np.median(np.nonzero(sub[y])[0]))/wc)
    return np.array(ys),np.array(xs)
