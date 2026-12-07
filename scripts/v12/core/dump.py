import pymupdf,glob,os
O='/Users/gasimmammadov/sinkite_ml_work_v2/v12/core/txt'; os.makedirs(O,exist_ok=True)
for f in sorted(glob.glob('/Volumes/T9/DISKOS_Data/161537853/34_8-1/ROCK_AND_CORE/*CORE_CONV*.PDF')+glob.glob('/Volumes/T9/DISKOS_Data/161537853/34_8-4_S/ROCK_AND_CORE/*.PDF')):
    try: d=pymupdf.open(f)
    except Exception as e: print(f,e); continue
    if d.page_count<2: continue
    with open(os.path.join(O,os.path.basename(f)+'.txt'),'w') as fo:
        for i in range(d.page_count):
            fo.write(f'\n=====PAGE {i+1}=====\n'+d[i].get_text())
