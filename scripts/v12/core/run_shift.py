import sys,csv,json; sys.path.insert(0,'/Users/gasimmammadov/sinkite_ml_work_v2/v12/core')
from shift_match import *
SOD={}
for r in csv.DictReader(open('/Users/gasimmammadov/sinkite_ml_work_v2/v12/core/src/sodir_wellbore_core.csv',encoding='utf-8-sig')):
    if r['wlbName'] in('34/8-1','34/8-4 S'): SOD.setdefault(r['wlbName'],{})[int(r['wlbCoreNumber'])]=(float(r['wlbCoreIntervalTop']),float(r['wlbCoreIntervalBottom']))
cfg={'34/8-1':dict(pdf=R+'34_8-1/ROCK_AND_CORE/34_8-1_CORE_CONV_1986-02-28_REPORT_1.PDF',pages=[3,4,5,6,7],xc=(0.20,0.405),xl=(0.405,0.48),gr=['gr_81_ldt','gr_81_isf','sgr_81_ngt'],src='1986-02-28 core gamma'),
 '34/8-4 S':dict(pdf=R+'34_8-4_S/ROCK_AND_CORE/34_8-4_S_CORE_CONV_1991-04-30_REPORT_1.PDF',pages=[4,5,6,7,8,9,10],xc=(0.133,0.34),xl=(0.343,0.41),gr=['gr_84_hyb','gr_84_dil','sgr_84_ldt'],src='1991-04-30 core gamma')}
res=[]
for well,c in cfg.items():
    for pg in c['pages']:
        cd,cv,info=page_curve(c['pdf'],pg,c['xc'],c['xl'],'x')
        for core,(top,base) in SOD[well].items():
            m=(cd>=top-0.2)&(cd<=base+0.2)
            if m.sum()<0.3*(base-top+0.4)/0.0221: continue
            out=dict(well=well,core=core,page=pg,segs=info['segs'])
            for gn in c['gr']:
                wd,wv=load_gr(gn)
                try: out[gn]=match(cd[m],cv[m],wd,wv,top,base)
                except Exception: out[gn]=None
            res.append(out); pass
json.dump(res,open('/Users/gasimmammadov/sinkite_ml_work_v2/v12/core/work/shift_results.json','w'),default=float)
