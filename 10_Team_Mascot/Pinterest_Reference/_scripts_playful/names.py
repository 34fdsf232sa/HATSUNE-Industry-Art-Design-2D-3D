import json,sys
c=json.load(open(sys.argv[1])); json.dump([x['h']+'.jpg' for x in c],open(sys.argv[2],'w'))
