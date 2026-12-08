"""Run the frozen Pulse detector (DIPLO 85fd7d9, variability_v1.yaml) on the sealed inputs. Reads no answer key.
Usage: PYTHONPATH=<diplo at 85fd7d9>/tools python run_set.py <inputs.csv> <raw.jsonl>"""
import csv, json, os, sys, time
from transit import variability
inputs, out = sys.argv[1], sys.argv[2]
cal = variability.load(1)
rows = list(csv.DictReader(open(inputs)))
t0 = time.time()
res = variability.run_many([int(r['tic']) for r in rows], workers=int(os.environ.get('WORKERS', '4')), cal=cal)
with open(out, 'w') as fh:
    for r, x in zip(rows, res):
        x.update(id=r['id'], tic=int(r['tic']))
        fh.write(json.dumps(x) + '\n')
print('ran', len(rows), 'stars in', round(time.time() - t0), 's; not measured', sum(1 for x in res if x.get('not_measured')))
