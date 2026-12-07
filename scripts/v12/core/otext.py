import json,sys
def otext(f):
    d=json.load(open(f)); o=sorted(d['obs'],key=lambda o:o[3]+o[5]/2)
    lines=[];cur=[];
    for r in o:
        y=r[3]+r[5]/2
        if cur and abs(y-cur[-1][0])>0.008: lines.append(cur);cur=[]
        cur.append((y,r))
    if cur: lines.append(cur)
    return '\n'.join(' '.join(t[1][0] for t in sorted(l,key=lambda t:t[1][2])) for l in lines)
if __name__=='__main__':
    for f in sys.argv[1:]: print('#####',f.split('_')[-1]); print(otext(f))
