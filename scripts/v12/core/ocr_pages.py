"""Render PDF pages and run Vision OCR (ocrbox). Cache to ocr/<stem>_p<N>.json
usage: ocr_pages.py file.pdf first last [px]"""
import pymupdf,sys,os,subprocess,json
f=sys.argv[1]; a,b=int(sys.argv[2]),int(sys.argv[3]); px=int(sys.argv[4]) if len(sys.argv)>4 else 2600
H=os.path.dirname(os.path.abspath(__file__)); O=H+'/'+os.environ.get('OCRDIR','ocr'); os.makedirs(O,exist_ok=True)
T='/private/tmp/claude-501/s/964221347074/scratchpad/im'; os.makedirs(T,exist_ok=True)
stem=os.path.basename(f).replace('.PDF','')
d=pymupdf.open(f)
for p in range(a,min(b,d.page_count)+1):
    out=f'{O}/{stem}_p{p}.json'
    if os.path.exists(out): continue
    pg=d[p-1]; z=px/max(pg.rect.width,pg.rect.height)
    img=f'{T}/{stem}_p{p}.png'
    pg.get_pixmap(matrix=pymupdf.Matrix(z,z),colorspace=pymupdf.csGRAY).save(img)
    r=subprocess.run([H+'/ocrbox',img],capture_output=True,text=True).stdout.strip()
    open(out,'w').write(r); os.remove(img)
