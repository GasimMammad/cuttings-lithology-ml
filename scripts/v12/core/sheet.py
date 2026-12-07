"""Make review sheets: stack row crops for flagged rows. usage: sheet.py pdf issues.json prefix x0 x1 [perpage]"""
import pymupdf,sys,json
from PIL import Image,ImageDraw
def make(pdf,items,prefix,x0,x1,hh=0.0115,px=1500,per=22):
    d=pymupdf.open(pdf); sheets=[]; cur=[]
    for it in items:
        page,y,label=it
        pg=d[page-1]; r=pg.rect
        clip=pymupdf.Rect(r.width*x0,r.height*(y-hh),r.width*x1,r.height*(y+hh))
        z=px/clip.width
        pm=pg.get_pixmap(matrix=pymupdf.Matrix(z,z),colorspace=pymupdf.csGRAY,clip=clip)
        im=Image.frombytes('L',(pm.width,pm.height),pm.samples)
        cur.append((label,im))
        if len(cur)==per: sheets.append(cur);cur=[]
    if cur: sheets.append(cur)
    outs=[]
    for k,sh in enumerate(sheets):
        H=sum(im.height+14 for l,im in sh); W=max(im.width for l,im in sh)
        S=Image.new('L',(W,H),255); dr=ImageDraw.Draw(S); y=0
        for l,im in sh:
            dr.text((2,y),l,fill=0); y+=12; S.paste(im,(0,y)); y+=im.height+2
        f=f'{prefix}_{k+1}.png'; S.save(f); outs.append(f)
    return outs
