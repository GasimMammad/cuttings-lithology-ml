import pymupdf,glob
for f in sorted(glob.glob('/Volumes/T9/DISKOS_Data/161537853/34_8-*/ROCK_AND_CORE/*.PDF')):
    if 'GCH' in f: continue
    d=pymupdf.open(f); n=d.page_count
    t=sum(len(d[i].get_text().strip())>=50 for i in range(n))
    print(f.split('/')[-1], n, 'textpages',t, d[0].rect)
