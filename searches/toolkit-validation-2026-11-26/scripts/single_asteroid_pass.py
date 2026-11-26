"""SkyBoT asteroid check (gate A1) for every single dip that passed the other v2 gates.

  python3 single_asteroid_pass.py EVENTS.csv OUT.csv     (targets from cases/TIC193980106/data/targets.csv)
Re-run on the rows whose a1_status is UNMEASURED if SkyBoT was busy (it often is).
"""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../../tools'))
from transit import asteroid

R = pd.read_csv(sys.argv[1])
tg = pd.read_csv(os.path.join(HERE, '../../../cases/TIC193980106/data/targets.csv')).set_index('ID')
x = R[R.fail_v2 == 'PASS'].copy()


def q(r):
    s = tg.loc[r.tic]; st, h = asteroid.near(float(s.ra), float(s.dec), float(r.t))
    return st, json.dumps(h)


with ThreadPoolExecutor(6) as ex:
    out = list(ex.map(q, [r for _, r in x.iterrows()]))
x['a1_status'] = [o[0] for o in out]; x['a1_hits'] = [o[1] for o in out]
x.to_csv(sys.argv[2], index=False)
