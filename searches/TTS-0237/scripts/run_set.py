"""Run the Pulse detector on every star of a sample and save raw numbers. Usage: python -I run_set.py <sample.csv> <out.jsonl> [chance_smooth chance_box]
Always forces the period step to run (chance 0 unless given) so strengths and periods are kept for every star."""
import csv, json, sys, os, time
sys.path.insert(0, '/home/user/diplo/tools')
from transit import variability, data
import copy
sample, out = sys.argv[1], sys.argv[2]
cal = copy.deepcopy(variability.load(1))
cs, cb = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (-1e9, -1e9)
cal['chance'] = dict(smooth_strength=cs, box_strength=cb)
done = set()
if os.path.exists(out):
    done = {json.loads(l)['tic'] for l in open(out)}
rows = [r for r in csv.DictReader(open(sample)) if int(r['tic']) not in done]
W = int(os.environ.get('WORKERS', '1'))
t0 = time.time()
allres = variability.run_many([int(r['tic']) for r in rows], workers=W, cal=cal)
with open(out, 'a') as fh:
    for r, res in zip(rows, allres):
        tic = int(r['tic'])
        res.get('fold', {}).pop('folded', None) if False else None
        res.update(tic=tic, group=r.get('group'), truth_period=r.get('truth_period'), id=r.get('id'), secs=round(time.time() - t0, 1))
        fh.write(json.dumps(res) + '\n'); fh.flush()
        print(tic, r.get('group'), res.get('found'), res.get('kind'), res.get('spacing_period_d'), res['secs'], flush=True)
