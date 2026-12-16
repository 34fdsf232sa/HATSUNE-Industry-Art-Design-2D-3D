import json,sys
s=json.load(open(sys.argv[1]))
print(' '.join(x[1] for x in s['queue']))
