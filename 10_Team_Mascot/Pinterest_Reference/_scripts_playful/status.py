import json,sys
s=json.load(open(sys.argv[1]));print(len(s['pages']),len(s['queue']))
print([(v['slug'],len(v['imgs'])) for v in s['pages'].values()])
print([x[1] for x in s['queue']][:60])
