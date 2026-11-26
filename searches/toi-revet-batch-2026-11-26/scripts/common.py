"""Shared helpers for the batch TOI re-vet (2026-11-26). Generalised from the TOI-7871.01 scripts
(discovery-tess-planets/toi-revet/TIC279475441/scripts). Every step: python3 <step>.py <TIC> ; writes
JSON into ~/work/rv/<TIC>/ (local disk; small outputs are copied to the project folder at the end)."""
import sys, os, json, numpy as np
sys.path.insert(0, '/mnt/project-files/shared-data')
import lccache as lc
ROOT = os.path.expanduser('~/work/rv')
T = json.load(open(os.path.join(ROOT, 'targets.json')))
BY_TIC = {v['tic']: v for v in T.values()}
MODEL = 'claude-opus-5-5'

def target(tic):
    return BY_TIC[int(tic)]

def wdir(tic):
    d = os.path.join(ROOT, str(int(tic))); os.makedirs(d, exist_ok=True); return d

def save(tic, name, obj):
    p = os.path.join(wdir(tic), name)
    json.dump(obj, open(p, 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    return p

def load(tic, name):
    p = os.path.join(wdir(tic), name)
    return json.load(open(p)) if os.path.exists(p) else None

def phase(t, P, T0):
    """signed time from nearest transit, days"""
    return (((t - T0) / P + 0.5) % 1 - 0.5) * P

def flux_col(src):
    return 'pdcsap_flux' if src == 'tess-spoc' else 'sap_flux'

def raw(tic, src):
    """undetrended, per-sector normalised good-quality flux; None if no data"""
    d = lc.lightcurve(int(tic), src)
    if not d.sectors: return None
    g = d.good(); t = np.asarray(g['time'], float); s = np.asarray(g['sector'], int)
    f = np.asarray(g[flux_col(src)], float)
    ok = np.isfinite(t) & np.isfinite(f) & (f > 0); t, f, s = t[ok], f[ok], s[ok]
    for sec in np.unique(s):
        m = s == sec; f[m] /= np.median(f[m])
    return dict(t=t, f=f, s=s, fetched=d.meta.get('fetched_utc', ''), meta=d.meta)

def detrended(tic, src):
    p = os.path.join(wdir(tic), f'lc_{src}.npz')
    return dict(np.load(p)) if os.path.exists(p) else None

def held_out_sector(tgt):
    """first sector NOT used by the search that produced the TOI (e.g. 'qlp-s87-faintsearch' -> 88)"""
    import re
    m = re.search(r's(\d+)(?:-s(\d+))?', tgt['source'])
    if not m: return None
    return int(m.group(2) or m.group(1)) + 1
