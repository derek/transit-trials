import json
rows=[json.loads(l) for l in open('search_spoc.jsonl')]
spoc=[r for r in rows if 'error' not in r]
spoc_t={r['tic'] for r in spoc}
q=[json.loads(l) for l in open('search_qlp.jsonl')]
qok=[r for r in q if 'error' not in r]
qt={r['tic'] for r in qok}
src={int(t):'spoc' for t in spoc_t}; src.update({int(t):'qlp' for t in qt-spoc_t})
json.dump(src,open('source.json','w'))
with open('search.jsonl','w') as f:
    for r in spoc+qok: f.write(json.dumps(r)+'\n')
print(len(spoc_t),len(qt),'neither:',len({r['tic'] for r in rows}-spoc_t-qt))
