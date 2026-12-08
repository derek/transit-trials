"""Times the job-list building of `tools/scorecard.py --deep` (the part that loads real light curves to set up the
planted fakes), without running any search. Used by the "scorecard profile" workflow to find where the final
collector step of the deep scorecard spends its time. Changes nothing about any result."""
import os, sys, time, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, ROOT)
import scorecard as sc
from transit import data
T = collections.defaultdict(lambda: [0, 0.0])
def wrap(mod, name):
    f = getattr(mod, name)
    def g(*a, **k):
        t = time.time()
        try: return f(*a, **k)
        finally: T[name][0] += 1; T[name][1] += time.time() - t
    setattr(mod, name, g)
for n in ('load', 'star', 'good'): wrap(data, n)
sc.shard_jobs = lambda jobs, k, n, costs=None: []        # build the list, run nothing
t0 = time.time()
sc.deep(4, resume_dir=os.environ.get('RESUME', '/tmp/empty-resume'), shard=(0, 1))
print(f'job-list build total: {time.time() - t0:.0f} s')
for n, (c, s) in sorted(T.items(), key=lambda x: -x[1][1]): print(f'  data.{n}: {c} calls, {s:.0f} s')
