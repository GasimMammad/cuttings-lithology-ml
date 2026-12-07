import pymupdf,sys
pdf,p,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; x0,y0,x1,y1=map(float,sys.argv[4].split(',')); px=int(sys.argv[5]) if len(sys.argv)>5 else 1800
d=pymupdf.open(pdf); pg=d[p-1]; r=pg.rect
clip=pymupdf.Rect(r.width*x0,r.height*y0,r.width*x1,r.height*y1)
z=px/clip.width
pg.get_pixmap(matrix=pymupdf.Matrix(z,z),colorspace=pymupdf.csGRAY,clip=clip).save(out)
