import pandas as pd, numpy as np, lasio, glob
W="/Volumes/T9/Wells/34_7-6"
import os
if not os.path.exists(W): 
    W=[p for p in glob.glob("/Volumes/T9/**/34_7-6",recursive=True)][0]
print(W)
l=lasio.read(W+"/34_7-6_DIFL_AC_GR__COMPOSITED.LAS",engine="normal").df(); g=l["GR"]; g=g[g>0]
print(list(l.columns))
low=g.rolling(9,center=True,min_periods=1).median()<25
idx=g.index.values; b=low.values
runs=[];s=None
for i,d in enumerate(idx):
    if not 1000<d<1900: continue
    if b[i] and s is None: s=d
    if not b[i] and s is not None:
        if d-s>8: runs.append((s,d,round(g[(g.index>=s)&(g.index<d)].median(),1)))
        s=None
print("GR<25 runs >8m",runs)
x=lasio.read(W+"/DRILLING/34_7-6_CUTTINGS_XRF_1.LAS",engine="normal").df(); x.index=np.round(x.index.values.astype(float),1)
print(list(x.columns)[:40])
t=pd.DataFrame({"SiAl":x.SI/x.AL,"Fe":x.FE,"Ti":x.TI,"S":x.S if "S" in x else np.nan})
print(t.loc[1140:1450].round(2).to_string())
for lo,hi in((1240,1270),(1230,1280),(1140,1200),(1380,1410),(1290,1340)): print(lo,hi,round(t.SiAl.loc[lo:hi].median(),2),len(t.loc[lo:hi]))
