import sys,json,collections
import ex_tbl as E
E.configure(dict(pdf='/Volumes/T9/DISKOS_Data/161537853/34_8-4_S/ROCK_AND_CORE/34_8-4_S_CORE_CONV_1991-06-30_REPORT_1.PDF',
 stem='34_8-4_S_CORE_CONV_1991-06-30_REPORT_1',
 cols=[('plug',.050),('depth',.097),('kgh',.150),('pmh',.187),('kah',.232),('kelh',.273),('kgv',.313),('pmv',.351),('kav',.395),('kelv',.435),('he',.468),('sm',.503),('so',.540),('sw',.572),('gd',.606)],
 tol=.016,center=True,desc_x=.625,crops=[(0.03,0.17),(0.17,0.30),(0.30,0.46),(0.46,0.625),(0.615,1.0)]))
if __name__=='__main__':
    pages=range(int(sys.argv[1]),int(sys.argv[2])+1)
    out=E.run(pages,'work_geco2.json')
    print(len(out))
    c=collections.Counter(f.split(':')[1] for r in out for f in r['flags']); print(c)
