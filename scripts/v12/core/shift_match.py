import sys,os,json,numpy as np,csv
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cgdig import *
R='/Volumes/T9/DISKOS_Data/161537853/'
def load_gr(name):
    z=np.load(os.path.dirname(os.path.abspath(__file__))+f'/work/{name}.npz'); return z['d'],z['v']
def smooth_resample(d,v,lo,hi,step=0.1,win=0.6):
    g=np.arange(lo,hi,step)
    vi=np.interp(g,d[~np.isnan(v)],v[~np.isnan(v)])
    k=max(1,int(round(win/step)))
    ker=np.ones(k)/k
    return g,np.convolve(np.pad(vi,(k,k),mode='edge'),ker,mode='same')[k:-k]
def match(cd,cv,wd,wv,top,base,smax=8.0,sstep=0.1,inner=0.4,win=0.6):
    """cd,cv: core-gamma depth/val arrays. returns dict"""
    m=(cd>=top+inner)&(cd<=base-inner)
    if m.sum()<50: return None
    g,c=smooth_resample(cd[m],cv[m],top+inner,base-inner,0.1,win)
    shifts=np.arange(-smax,smax+1e-9,sstep); rs=[]
    for s in shifts:
        gg,w=smooth_resample(wd,wv,top+inner+s,base-inner+s,0.1,win)
        n=min(len(c),len(w)); 
        a,b=c[:n],w[:n]
        rs.append(np.corrcoef(a,b)[0,1] if np.std(a)>0 and np.std(b)>0 else np.nan)
    rs=np.array(rs); i=np.nanargmax(rs)
    # second best peak outside +-1m of best
    mask=abs(shifts-shifts[i])>1.0
    j=np.nanargmax(np.where(mask,rs,-9))
    r0=rs[np.argmin(abs(shifts))]
    return dict(shift=round(float(shifts[i]),2),r=round(float(rs[i]),3),r0=round(float(r0),3),second_shift=round(float(shifts[j]),2),second_r=round(float(rs[j]),3),n=int(len(c)),len_m=round(base-top,2))
def page_curve(pdf,page,xcurve,xlab,tag):
    img=render(pdf,page)
    g=gridlines(img,*xcurve); l=labels(img,*xlab,tag); f=fit_depth(g,l)
    ys,xs=curve(img,*xcurve,g,margin=0.01)
    return depth_of(ys,f),xs,dict(nlab=len(l),segs=[(round(a,2),int(n)) for a,lo,hi,n in f[1]],mpp=f[0])
