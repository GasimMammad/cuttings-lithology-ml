import pymupdf,sys
f,p,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; px=int(sys.argv[4]) if len(sys.argv)>4 else 2400
d=pymupdf.open(f); pg=d[p-1]; z=px/max(pg.rect.width,pg.rect.height)
clip=None
if len(sys.argv)>5:
    x0,y0,x1,y1=map(float,sys.argv[5].split(',')); r=pg.rect; clip=pymupdf.Rect(r.width*x0,r.height*y0,r.width*x1,r.height*y1)
pg.get_pixmap(matrix=pymupdf.Matrix(z,z),colorspace=pymupdf.csGRAY,clip=clip).save(out)
