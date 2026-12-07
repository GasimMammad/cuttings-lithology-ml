"""Column-strip OCR for GECO plug tables. strips.py pdf page -> prints rows. Library use: strip_rows(pdf,page,cols,px)"""
import pymupdf,subprocess,os,json,sys
H=os.path.dirname(os.path.abspath(__file__)); T='/private/tmp/claude-501/s/964221347074/scratchpad/im'
def ocr_images(paths):
    out=subprocess.run([H+'/ocrbox']+paths,capture_output=True,text=True).stdout.strip().split('\n')
    return [json.loads(l)['obs'] for l in out]
def strip_ocr(pdf,page,cols,px=4200,ytop=0.0,ybot=1.0,doc=None):
    """cols: dict name->(x0,x1) fractions. returns {name:[(yc,text,conf)]} y as page fraction"""
    d=doc or pymupdf.open(pdf); pg=d[page-1]; r=pg.rect; z=px/max(r.width,r.height)
    paths=[];names=[]
    for n,(x0,x1) in cols.items():
        clip=pymupdf.Rect(r.width*x0,r.height*ytop,r.width*x1,r.height*ybot)
        p=f'{T}/s_{os.getpid()}_{n}.png'
        pg.get_pixmap(matrix=pymupdf.Matrix(z,z),colorspace=pymupdf.csGRAY,clip=clip).save(p)
        paths.append(p);names.append(n)
    res=ocr_images(paths)
    for p in paths: os.remove(p)
    out={}
    for n,obs in zip(names,res):
        out[n]=sorted([(ytop+(o[3]+o[5]/2)*(ybot-ytop),o[0],round(o[1],2)) for o in obs])
    return out
