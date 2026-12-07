# Manual visual corrections (read from page crops) for 34/8-1 CORE_CONV 1986-03-31. Keys: plug no. Fields: kah,kelh,kav,kelv,he,sm,so,sw,gd.
# 'NP:xxx' = printed no-plug/no-measurement code; None = blank cell.
C={
'23':dict(kah='NP:nmp',kelh=None),
'24':dict(kah='781',kelh='759',kav='632',kelv='612',he='30.9',sm='28.1',so='3.0',sw='45.8',gd='2.67'),
'25':dict(kah='537',kelh='520',kav='460',kelv='445',he='29.1',gd='2.67'),
'26':dict(kah='905',kelh='881',kav='733',kelv='712',he='32.7',gd='2.67'),
'27':dict(kah='306',kelh='294',kav='120',kelv='113',he='27.2',sm='28.9',so='3.0',sw='43.7',gd='2.66'),
'40':dict(kah='338',kelh='325',kav='269',kelv='258',he='29.7',gd='2.67'),
'42':dict(kah='369',kelh='356',kav='285',kelv='273',he='30.8',sm='27.4',so='2.4',sw='38.1',gd='2.67'),
'44':dict(kah='162',kelh='153',kav='95.3',kelv='89.6',he='27.0',gd='2.68'),
'51':dict(kah='372',kelh='358',kav='51.7',kelv='47.9',he='30.8',sm='29.6',so='4.0',sw='51.5',gd='2.65'),
'68':dict(kah='213',kelh='203',kav='206',kelv='196',he='25.5',gd='2.74'),
'69':dict(kah='245',kelh='234',kav='441',kelv='426',he='28.5',sm='28.6',so='5.1',sw='52.8',gd='2.72'),
'70':dict(kah='380',kelh='366',kav='255',kelv='244',he='30.7',gd='2.69'),
'75':dict(kah='NP:npp',kelh=None,kav=None,kelv=None,he=None,sm='33.0',so='3.7',sw='43.2',gd=None),
'93':dict(kah='158',kelh='150',kav='107',kelv='101',he='28.1',gd='2.74'),
'96':dict(kah='190',kelh='181',kav='68.8',kelv='64.1',he='27.4',gd='2.70'),
'106':dict(kah='NP:nmp',kelh=None,kav='NP:nmp',kelv=None,he='NP:nmp',gd=None),
'155':dict(kah='NP:npp',kelh=None,kav=None,kelv=None,he=None,sm='22.41',so='6.1',sw='14.6',gd=None),
'162':dict(kah='NP:nmp',kelh=None,kav='0.42',kelv='0.32',he='22.2',gd='2.69'),
'168':dict(kah='NP:nmp',kelh=None,kav='NP:nmp',kelv=None,he='10.7',gd='2.59'),
'178':dict(kah='0.16',kelh='0.12',kav='0.45',kelv='0.34',he='16.3',sm='17.9',so='3.0',sw='26.9',gd='2.66'),
'187':dict(kah='NP:nmp',kelh=None,kav='0.091',kelv='0.067',he='16.6',sm='19.9',so='6.7',sw='48.5',gd='2.67'),
'215':dict(kelh='4467'),
'226':dict(kelh='2238',kav='1085',kelv='1058'),
'282':dict(kav='1297',kelv='1267',he='26.7',sm='29.1',so='1.2',sw='51.5'),
'322':dict(kav='2039',kelv='1999'),
'353':dict(kah='392',kelh='377',kav='530',kelv='813'),   # printed kel>ka: probable typo in report, recorded as printed
'360':dict(sm='26.6',so='2.7',sw='63.3'),
'379':dict(sm='23.2',so='6.3',sw='64.1'),
'416':dict(kah='157',kelh='149',gd='2.66'),
'418':dict(kah='196',kelh='284',kav='182',kelv='173'),   # printed kel>ka: probable typo in report
'490':dict(kav='NP:nmp',kelv=None),
'519':dict(kah='NP:npp'),
'523':dict(kah='NP:nhpp',kav='NP:nmp'),
'562':dict(kah='0.022',kelh='0.016',kav='0.013',kelv='0.001'),
}
PRINTED_ANOMALY={'353':'kelv(813)>kav(530) as printed','418':'kelh(284)>kah(196) as printed','562':'kelv 0.001 << kav 0.013 as printed'}
