"""One row per lead (data/results.csv), the headline numbers (numbers.json) and the verdict rows for the shared
verdicts table (with --record; needs TT_MODEL, docs/MODELS.md). Every number here is read from the raw outputs
of s02 (data/timing/), s03 (data/pixels/), the literature look-ups (data/literature/) and s06."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import numpy as np, pandas as pd
D = os.path.join(HERE, '..', 'data')
L = pd.read_csv(os.path.join(D, 'leads.csv'))
loo = json.load(open(os.path.join(D, 'leave_one_out.json')))
VSX_NOTE = {464413844: 'catalogued spotted (rotating) variable: ASAS-SN / VSX ASASSN-V J184721.91-603224.1, ROT, 10.648 d, 0.11 mag'}
rows = []
for l in L.itertuples():
    tic = int(l.tic)
    tm = json.load(open(os.path.join(D, 'timing', f'{tic}.json')))
    px = json.load(open(os.path.join(D, 'pixels', f'{tic}.json')))
    lit = json.load(open(os.path.join(D, 'literature', str(tic), 'literature_lookup.json')))
    g = (tm.get('gaia') or [{}])[0]
    pc = tm.get('period_check', {})
    v = tm.get('gaia_timing') or 'unmeasured'
    lo = loo.get(str(tic), {})
    if v == 'follows_gaia_orbit' and px['host']['outcome'] == 'pass' and lo.get('same_sign'):
        cls = 'triple: eclipses follow the Gaia orbit'
    elif v == 'not_on_gaia_orbit':
        cls = 'ruled out as a triple: eclipses do not follow the Gaia orbit'
    elif v in ('unmeasured',) or tm.get('unmeasured'):
        cls = 'lead: timing test not measured'
    else:
        cls = 'lead: timing test undecided'
    rows.append(dict(
        tic=tic, source_id=int(l.source_id), cls=cls, gaia_type=g.get('type'), gaia_P=g.get('P'), gaia_e=g.get('e'),
        search_P=tm['search_P'], period_decision=pc.get('decision'), P_true=tm.get('P_true'),
        depth_main=tm.get('primary_depth'), depth_second=tm.get('secondary_depth'), second_phase=tm.get('secondary_phase'),
        second_snr=tm.get('secondary_snr'), n_main=tm.get('n_main'), n_second=tm.get('n_second'),
        sectors=len(tm.get('sectors', [])), sectors_timed=tm.get('n_sectors_timed'),
        sectors_tesscut=';'.join(map(str, tm.get('sources', {}).get('tesscut', []) or [])),
        timing_err_min=tm.get('timing_err_median_min'), predicted_swing_ptp_min=g.get('predicted_ptp_min'),
        c=g.get('c'), c_err=g.get('c_err'), fake_c_max=tm.get('fake_c_max'), injected_c1=tm.get('injected_c1_recovered_median'),
        loo_c_min=lo.get('c_min'), loo_c_max=lo.get('c_max'), loo_same_sign=lo.get('same_sign'),
        gaia_timing=v, gaia_timing_why=tm.get('gaia_timing_why') or tm.get('unmeasured'),
        pixel=px['host']['outcome'], pixel_why=px['host']['reason'], pixel_sectors=px['details'].get('sectors_used'),
        literature_checked=lit['checked_utc'], literature_items=len(lit['items']), vsx_on_star=len(lit.get('vsx') or []),
        note=VSX_NOTE.get(tic, '')))
R = pd.DataFrame(rows)
R.to_csv(os.path.join(D, 'results.csv'), index=False)
sc = json.load(open(os.path.join(D, 'sign_check', 'summary.json')))
num = dict(leads=len(R), classes=R.cls.value_counts().to_dict(), pixel_on_target=int((R.pixel == 'pass').sum()),
           period_doubled=int((R.period_decision == 'double').sum()), period_halved=int((R.period_decision == 'halve').sum()),
           sign_check={k: dict(c=v.get('c'), c_err=v.get('c_err'), type=v.get('gaia_type'), verdict=v.get('verdict')) for k, v in sc.items()},
           source='searches/TTS-0073/data/results.csv (from data/timing, data/pixels, data/literature, data/leave_one_out.json)')
json.dump(num, open(os.path.join(HERE, '..', 'numbers.json'), 'w'), indent=1, default=str)
print(R[['tic', 'cls', 'P_true', 'c', 'c_err', 'fake_c_max', 'sectors_timed', 'pixel']].to_string())
print(json.dumps(num, indent=1, default=str))

if '--record' in sys.argv:
    from transit import record
    MODEL = os.environ.get('TT_MODEL') or sys.exit('set TT_MODEL')
    src = 'searches/TTS-0073/README.md'
    rec = record.Recorder('gaia-dark-partner-triples-followup', 'deep_tests_v6;TTS-0073 gaia timing rule', MODEL, data_kind='real', source=src)
    run = rec.run
    for r in R.itertuples():
        tic = int(r.tic); sid = f'P={r.P_true:.6f}d'
        px = json.load(open(os.path.join(D, 'pixels', f'{tic}.json')))['host']
        run.add(tic, 'pixel.host', px['outcome'], value=px.get('value'), threshold=px.get('cut') or 'others dchi2 > 9',
                reason=px['reason'][:200], signal_id=sid)
        lit = json.load(open(os.path.join(D, 'literature', str(tic), 'literature_lookup.json')))
        run.add(tic, 'novelty.literature', 'pass' if tic not in VSX_NOTE else 'fail', value=len(lit['items']),
                reason=(VSX_NOTE.get(tic) or 'no eclipse, timing or triple-star claim among the hits (read by hand; Bashi+2024 ΔK below their triple cut where listed)') + f"; looked up {lit['checked_utc']}",
                signal_id=sid)
        run.add(tic, 'etv.period_check', 'info', value=r.P_true, reason=f'{r.period_decision}: search period {r.search_P:.6f} d -> {r.P_true:.6f} d', signal_id=sid)
        if r.gaia_timing == 'unmeasured' or not np.isfinite(r.c if r.c is not None else np.nan):
            run.add(tic, 'etv.gaia_orbit_timing', 'unmeasured', reason=str(r.gaia_timing_why)[:250], signal_id=sid)
        else:
            out = {'follows_gaia_orbit': 'pass', 'not_on_gaia_orbit': 'fail'}.get(r.gaia_timing, 'unmeasured')
            run.add(tic, 'etv.gaia_orbit_timing', out, value=float(r.c), threshold='|c| > 5x fakes and 5 sigma; >= 5 sectors',
                    reason=f'{r.gaia_timing}: {r.gaia_timing_why}; Gaia {r.gaia_type} {r.gaia_P:.1f} d; leave-one-season-out c {r.loo_c_min} to {r.loo_c_max}'[:300], signal_id=sid)
            run.add(tic, 'etv.injection_recovery', 'pass' if abs((r.injected_c1 or 0) - 1) <= 0.3 else 'fail', value=r.injected_c1,
                    threshold='planted c = 1 recovered within 0.3', signal_id=sid)
        vmap = {'triple': 'pass', 'ruled': 'fail'}
        run.add(tic, 'verdict', vmap.get(r.cls.split(' ')[0].rstrip(':'), 'info'), reason=f'{r.cls}' + (f'; {r.note}' if r.note else ''), signal_id=sid)
    print(rec.flush())
