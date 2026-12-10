import json
N='searches/TTS-0284/control/data/'
cat=json.load(open(N+'swarm_catalog.json')); PT=json.load(open(N+'pair_tests.json'))
for g in cat:
    r=PT[g['id'][4:].lstrip('0')]; g['pair_tests']=r['tests']; g['pair_numbers']=r.get('numbers',{})
json.dump(cat,open(N+'swarm_catalog.json','w'),indent=1)
