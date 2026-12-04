"""Verdict rows (one per star and test) for slice 3: search.screened (real + upside-down) for every star or unmeasured; for stars with dips at
Gaia's period novelty.known_object; for the leads tested: chance test, eclipse count, pixel host (7 stars), and
TRICERATOPS = unmeasured for the leads that hold up. Needs TT_MODEL. Run from the work folder."""
import os, sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import pandas as pd, verdicts as vd
from transit import record
MODEL = os.environ.get('TT_MODEL') or sys.exit('set TT_MODEL')
S = pd.read_csv('stars.csv'); M = pd.read_csv('matches.csv'); L = pd.read_csv('leads_final.csv').set_index('tic')
PIX = {int(f[4:-5]): json.load(open('out/' + f)) for f in os.listdir('out') if f.startswith('pix_') and f.endswith('.json')}
SAMPLE, TV = 'gaia-dr4-edgeon-orbits-s6', 'periodic_gates_v8 search cuts;gaia-period-match-TTS-0152;gaia-period-chance-triage-TTS-0165;odd-even-20pct-TTS-0170-applied-TTS-0172'
src = 'searches/TTS-0174/README.md'
real = record.Recorder(SAMPLE, TV, MODEL, data_kind='real', source=src, vd=vd)
inv = record.Recorder(SAMPLE, TV, MODEL, data_kind='inverted', source=src, vd=vd)
for r in S.itertuples():
    tic = int(r.tic)
    if r.cls == 'unmeasured':
        real.unmeasured(tic, 'search.screened', r.why); inv.unmeasured(tic, 'search.screened', r.why); continue
    nr = int(((M.tic == tic) & ~M.invert).sum()); ni = int(((M.tic == tic) & M.invert).sum())
    real.screened(tic, nr, None); inv.screened(tic, ni, None)
    if r.cls == 'no dips at Gaia period':
        real.verdict(tic, '', 'info', f'no signal at Gaia DR4 orbit period {r.gaia_P:.3f} d'); continue
    sid = f'P={r.P_orbit_tess:.4f}d'
    why = str(r.why) if isinstance(r.why, str) else ''
    real.run.add(tic, 'novelty.known_object', 'fail' if (r.cls.startswith('known') or tic == 309706522) else 'pass', value=r.P_orbit_tess,
                 threshold='period match n/m<=10 within 0.3%; TESS EB cat, VSX <=3", TOI/CTOI/TCE, TESS-SPOC FFI report', signal_id=sid, reason=why)
    txt = f'{r.cls}; eclipses at {r.P_orbit_tess:.4f} d vs Gaia DR4 orbit {r.gaia_P:.4f} d'
    if tic in L.index and r.cls.startswith('uncat'):
        l = L.loc[tic]; sid = f'P={l.P_fit * (2 if l.TESS_pattern == "P/2" else 1):.4f}d' if False else sid
        real.run.add(tic, 'search.screened', 'info', value=float(l.chance_p_real), reason=f'chance test at Gaia period: real p={l.chance_p_real:.3f}, upside-down p={l.chance_p_upside_down:.3f} (150 decoy periods each)', signal_id=sid)
        real.run.add(tic, 'vet.transit_count', 'pass' if l.n_eclipses_3sigma >= 3 else 'fail', value=float(l.n_eclipses_3sigma), threshold='>=3 eclipses at 3 sigma', signal_id=sid)
        if tic in PIX:
            h = PIX[tic]['host']; o = {'pass': 'pass', 'fail': 'fail'}.get(h['outcome'], 'unmeasured')
            real.run.add(tic, 'pixel.host', o, value=h['value'] if isinstance(h['value'], (int, float)) else None, threshold=h['cut'], reason=h['reason'], signal_id=sid)
        if l.status in ('lead, holds up so far', 'lead, downgraded', 'lead, pixel test unmeasured'):
            real.unmeasured(tic, 'fpp.triceratops', "not run: about 70 min per star on the local machine, over this run's time box; stellar-sized eclipses need care. Queued for a follow-up run", signal_id=sid)
        txt = f'{l.status}: {l.status_why}'[:230]
    real.verdict(tic, sid, 'info', txt)
print(real.flush(), inv.flush())
