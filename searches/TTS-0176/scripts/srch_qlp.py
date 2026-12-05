"""Toolkit periodic search (DIPLO pinned, unchanged) on each sample star, real and upside-down, identical settings,
periods 4.5-35 d (covers Gaia's 10-30 d orbit period and its half). mask_above = frozen periodic_gates_v8 search cuts."""
import os, sys, json, traceback
from multiprocessing import Pool
import pandas as pd
import gates
from transit import data, periodic
from transit.outcome import jsonable
import numpy as np
def to_spoc(d):
    class B(dict): meta = {}
    # QLP renamed its corrected flux (KSPSAP_FLUX -> DET_FLUX) in later sectors; take whichever is finite per cadence
    nan = np.full(len(d['time']), np.nan)
    ks, kse = d.get('kspsap_flux', nan), d.get('kspsap_flux_err', nan)
    dt, dte = d.get('det_flux', nan), d.get('det_flux_err', nan)
    use = np.isfinite(ks)
    b = B(time=d['time'], sector=d['sector'], pdcsap_flux=np.where(use, ks, dt), pdcsap_flux_err=np.where(use, kse, dte),
          quality=d['quality'], sap_bkg=d['sap_bkg'], mom_centr1=d['sap_x'], mom_centr2=d['sap_y'])
    b.meta = getattr(d, 'meta', {}); return b

def load_qlp(tic, source='qlp', sectors=None):
    try:
        d = data.lc.lightcurve(int(tic), 'qlp', sectors=sectors)
    except data.lc.FetchError as e:
        raise data.Unavailable(f'archive error: {e}') from e
    if d is None or len(d.get('time', [])) == 0:
        raise data.Unavailable('no QLP light curve in the archive')
    return data.from_bundle(to_spoc(d))
data.load = load_qlp
CAL = gates.load('periodic_gates', 8)
MASK = dict(CAL['gates'][0]['cut_by']['cuts'])
def job(tic):
    out = []
    try:
        L = data.load(tic); st = data.star(tic, gaia=False)
        for inv in (False, True):
            r = periodic.search(L, st, invert=inv, pmin=4.5, pmax=35.0, mask_above=MASK); r['tic'] = int(tic); out.append(r)
    except Exception as e:
        err = f'{type(e).__name__}: {e}'[:300]
        out = [dict(tic=int(tic), invert=inv, error=err) for inv in (False, True)]
    return out
if __name__ == '__main__':
    print(MASK, flush=True)
    tics = [t for t,_ in json.load(open('numbers.json'))['unmeasured_list']]
    with open('search_qlp.jsonl', 'a') as fh, Pool(4) as p:
        for i, rs in enumerate(p.imap_unordered(job, tics)):
            for r in rs: fh.write(json.dumps(jsonable(r)) + '\n')
            fh.flush(); print(i + 1, len(tics), rs[0]['tic'], rs[0].get('error', ''), flush=True)
    open('search_qlp.done', 'w').write('ok')
