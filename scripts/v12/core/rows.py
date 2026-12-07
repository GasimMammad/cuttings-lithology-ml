import json,sys
def rows(path,tol=0.006):
    d=json.loads(open(path).read()); obs=d['obs']
    o=sorted(obs,key=lambda r:r[3]+r[5]/2)
    out=[];cur=[]
    for r in o:
        yc=r[3]+r[5]/2
        if cur and abs(yc-cur[-1][0])>tol: out.append(cur);cur=[]
        cur.append((yc,r))
    if cur: out.append(cur)
    res=[]
    for c in out:
        c=sorted(c,key=lambda t:t[1][2])
        res.append((sum(t[0] for t in c)/len(c),[(round(t[1][2],3),t[1][0],round(t[1][1],2)) for t in c]))
    return res
if __name__=='__main__':
    for y,r in rows(sys.argv[1]): print(round(y,3),' | '.join(f'{x}:{t}' for x,t,c in r))
