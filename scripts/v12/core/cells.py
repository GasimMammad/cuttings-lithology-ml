"""Cell-level multi-source extraction for tabular core-analysis pages."""
import json,re,pymupdf,os
H=os.path.dirname(os.path.abspath(__file__))
def src_tokens(pdf_doc,pdf,page,stem,center=False):
    """returns dict source->list of (xl,yc,text) in page-fraction coords"""
    pg=pdf_doc[page-1]; W,Hh=pg.rect.width,pg.rect.height
    S={}
    S['emb']=[(((w[0]+w[2])/2 if center else w[0])/W,(w[1]+w[3])/2/Hh,w[4]) for w in pg.get_text('words')]
    for tag,dr in (('v24','ocr'),('v36','ocr3400')):
        f=f'{H}/{dr}/{stem}_p{page}.json'
        if os.path.exists(f):
            d=json.load(open(f)); S[tag]=[(o[2]+(o[4]/2 if center else 0),o[3]+o[5]/2,o[0]) for o in d['obs']]
    return S
NUM=re.compile(r'^[<>]?\d*[.,]?\d+$')
def norm_num(t):
    t=t.strip()
    t=t.replace('O','0').replace('o','0').replace('l','1').replace('I','1').replace('|','1').replace('B','8').replace('S','5').replace(',','.').replace('·','.').replace('~','').replace('_','')
    return t

import subprocess
def crop_ocr(pdf_doc,pdf,page,stem,regions,zoom=6.0,cachedir='ocrcrop',center=False):
    """OCR vertical crops (x0,x1 page fractions, full height). returns list (xl,yc,text) page-fraction coords. cached."""
    os.makedirs(f'{H}/{cachedir}',exist_ok=True)
    out=[]
    pg=pdf_doc[page-1]; r=pg.rect
    for i,(x0,x1) in enumerate(regions):
        cf=f'{H}/{cachedir}/{stem}_p{page}_r{i}.json'
        if not os.path.exists(cf):
            img=f'/private/tmp/claude-501/s/964221347074/scratchpad/im/crop_{os.getpid()}.png'
            clip=pymupdf.Rect(r.width*x0,0,r.width*x1,r.height)
            pg.get_pixmap(matrix=pymupdf.Matrix(zoom,zoom),colorspace=pymupdf.csGRAY,clip=clip).save(img)
            res=subprocess.run([H+'/ocrbox',img],capture_output=True,text=True).stdout.strip()
            os.remove(img); open(cf,'w').write(res)
        d=json.load(open(cf))
        for o in d['obs']: out.append((x0+(o[2]+(o[4]/2 if center else 0))*(x1-x0),o[3]+o[5]/2,o[0]))
    return out
