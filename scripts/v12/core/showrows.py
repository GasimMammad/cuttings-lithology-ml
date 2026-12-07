import json,sys
o=json.load(open(sys.argv[1])); want=set(sys.argv[2].split(','))
for r in o:
    if r.get('plug') in want:
        print(r['plug'],r.get('depth'),*(str(r.get(c)) for c in ('kah','kelh','kav','kelv','he','sm','so','sw','gd')))
