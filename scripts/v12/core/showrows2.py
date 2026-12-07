import json,sys
o=json.load(open(sys.argv[1])); items=json.load(open(sys.argv[2]))
a,b=int(sys.argv[3]),int(sys.argv[4])
for it in items[a:b]:
    # "p10 id889 3079.00"
    p=int(it.split()[0][1:]); pl=it.split()[1][2:]
    for r in o:
        if r['page']==p and r.get('plug')==pl:
            print(pl,*(str(r.get(c)) for c in ('depth','kgh','pmh','kah','kelh','kgv','pmv','kav','kelv','he','sm','so','sw','gd')))
