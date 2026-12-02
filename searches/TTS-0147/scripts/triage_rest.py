"""Finish triage.jsonl for stars whose rows are missing (the first triage process was stopped at 12:40 UTC
by a session time limit). Same function and gates as triage.py; appends only stars not yet present."""
import glob, json, os, sys
from multiprocessing import Pool
from transit.outcome import jsonable
import triage
RUN = 'run'
have = {json.loads(l)['tic'] for l in open(os.path.join(RUN, 'triage.jsonl')) if l.strip()}
recs = [json.loads(l) for f in sorted(glob.glob(os.path.join(RUN, 'search_[0-9]*.jsonl'))) for l in open(f)]
todo = [r for r in recs if r['tic'] not in have]
print('missing', [r['tic'] for r in todo], flush=True)
with Pool(4) as p, open(os.path.join(RUN, 'triage.jsonl'), 'a') as fh:
    for rows in p.imap_unordered(triage.one, [(r, False) for r in todo]):
        for r in rows: fh.write(json.dumps(jsonable(r)) + '\n')
open(os.path.join(RUN, 'triage.jsonl.done'), 'w').write(str(len(recs)))
print('done', flush=True)
