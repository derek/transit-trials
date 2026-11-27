"""Null cutoff, real-signal funnel, Gaia-period check, verdict rows, numbers.json for this search.
  TT_MODEL=<id> python3 scripts/analyse.py [--record]
Each star is judged on one light curve: TESS-SPOC if it exists, else QLP (KSPSAP, or DET_FLUX for new
sectors), else home-made TESScut photometry. Cutoff per score = max(periodic_gates_v6 cutoff, highest
upside-down SDE that passes every other gate), so the frozen cutoff is never loosened."""
import glob, json, os, sys
from collections import Counter
sys.path.insert(0, '/home/user/transit-trial/tools')
import pandas as pd, numpy as np
import gates
from transit import record, pipeline
CAL = gates.load('periodic_gates', 6)
V6 = {'semi': 12.0, 'coherent': 14.86}
RUNS = ['data/run_spoc', 'data/run_qlp', 'data/run_qlp_det_flux', 'data/run_tesscut']
J = lambda p: [json.loads(l) for l in open(p)] if os.path.exists(p) else []
src, S, SI, T, TI = {}, {}, {}, [], []
for run in RUNS:
    srch = [r for f in sorted(glob.glob(f'{run}/search_[0-9]*.jsonl')) for r in J(f)]
    inv = {r['tic']: r for f in sorted(glob.glob(f'{run}/search_inv_*.jsonl')) for r in J(f)}
    for r in srch:
        if 'error' in r or r['tic'] in src:
            S.setdefault(r['tic'], r); continue
        src[r['tic']] = run; S[r['tic']] = r; SI[r['tic']] = inv[r['tic']]
    T += [r for r in J(f'{run}/triage.jsonl') if src.get(r['tic']) == run]
    TI += [r for r in J(f'{run}/triage_inv.jsonl') if src.get(r['tic']) == run]
U = pd.read_csv('data/unlisted.csv')
for tic in U.ID:                                             # never observed: not in any run
    S.setdefault(int(tic), dict(tic=int(tic), error='unavailable: no TESS light curve or cutout (not observed)'))
ok_but_g0 = lambda r: 'outcomes' in r and all(o[1] == 'pass' for o in r['outcomes'] if not o[0].startswith('G0'))
cut, nullmax = {}, {}
for m in V6:
    s = sorted([(r['peak']['sde'], r['tic'], r['vet']['P']) for r in TI if r.get('peak', {}).get('mode') == m and ok_but_g0(r)], reverse=True)
    nullmax[m] = dict(sde=round(s[0][0], 2), tic=s[0][1], P=round(s[0][2], 4), n_passing=len(s)) if s else None
    cut[m] = max(V6[m], s[0][0] if s else 0)
above = lambda r: r['peak']['sde'] > cut[r['peak']['mode']]
real = [r for r in T if 'outcomes' in r]
abv = [r for r in real if above(r)]
known = [r for r in abv if any(o[0].startswith('G0b') and o[1] == 'fail' for o in r['outcomes'])]
dups = [r for r in abv if r not in known and r.get('dup_of')]
new = [r for r in abv if r not in known and not r.get('dup_of')]
passed = [r for r in new if all(o[1] == 'pass' for o in r['outcomes'])]
fails = lambda r: [o[0] for o in r['outcomes'] if o[1] == 'fail']
first_fail = lambda r: next((o[0] for o in r['outcomes'] if o[1] != 'pass' and not o[0].startswith('G0')), None)
size_only = [r for r in abv if not r.get('dup_of') and fails(r) == ['G3_size']] + \
            [r for r in abv if r.get('dup_of') and fails(r) == ['G3_size']]
G = pd.read_csv('data/gaia_period_check.csv')
gt = [json.loads(l) for l in open('data/run_tesscut/gaia_period.jsonl')]
G = pd.concat([G[~G.tic.isin([g['tic'] for g in gt])], pd.DataFrame(gt)], ignore_index=True)
G['seen'] = (G.snr > 7.1) & (G.snr > G.null_snr + 3)        # 7.1 = G1_snr cut in periodic_gates_v6
G['ruled_out'] = G.limit3_ppm < 0.25 * G.gaia_depth_ppm
K = pd.read_csv('data/sample_known.csv', keep_default_na=False)
nums = dict(gaia_candidates=len(K), tic_matched=int((K.match == 'dr2_id').sum()),
            known_hosts=int((K.host.astype(str) == 'True').sum()),
            known_hosts_gaia_period_matches_known=int(((K.host.astype(str) == 'True') & (K.known_match != 'null')).sum()),
            unlisted=len(U), light_curve_source={os.path.basename(k): v for k, v in Counter(src.values()).items()},
            not_observed=sorted(int(t) for t in U.ID if int(t) not in src),
            cutoffs=cut, frozen_v6=V6, null_max_passing=nullmax,
            null_peaks_vetted=len([r for r in TI if 'outcomes' in r]), real_peaks_vetted=len(real),
            real_peaks_above_cut=len(abv), stars_above_cut=len({r['tic'] for r in abv}),
            above_cut_known=len(known), above_cut_copies=len(dups), above_cut_new=len(new),
            new_first_fail=dict(Counter(first_fail(r) for r in new)),
            new_passed_all_cheap=[dict(tic=r['tic'], P=r['vet']['P']) for r in passed],
            failed_only_size=sorted({(r['tic'], round(r['vet']['P'], 4)) for r in size_only}),
            gaia_period_seen=sorted(int(t) for t in G[G.seen].tic), gaia_period_ruled_out=sorted(int(t) for t in G[G.ruled_out].tic),
            new_detail=[dict(tic=r['tic'], P=round(r['vet']['P'], 4), sde=round(r['peak']['sde'], 1), mode=r['peak']['mode'],
                             depth_ppm=round(r['vet']['depth_ppm']), snr=round(r['vet']['snr'], 1), rp_re=r['vet'].get('rp_re'),
                             fails=fails(r), source=os.path.basename(src[r['tic']])) for r in new])
json.dump(nums, open('numbers.json', 'w'), indent=1, default=float)
G.to_csv('data/gaia_period_check_all.csv', index=False)
print(json.dumps({k: v for k, v in nums.items() if k != 'new_detail'}, indent=1, default=float))
if '--record' in sys.argv:
    model = os.environ['TT_MODEL']
    tv = 'periodic_gates_v6 (cutoffs raised to this sample null where higher)'
    SRC = 'searches/gaia-transit-candidates-2026-11-27'
    rec = record.Recorder('gaia-dr3-transit-candidates', tv, model, data_kind='real', source=SRC)
    for k in K[K.host.astype(str) == 'True'].itertuples():  # cheap gate: already a TOI/CTOI/confirmed/T16 host
        rec.run.add(int(k.tic), 'novelty.known_object', 'fail', reason=f'already listed: {k.names[:150]}',
                    signal_id=f'P={k.transit_period:.5f}d (Gaia DR3)')
    for g in G.itertuples():
        sid = f'P={g.P_gaia:.5f}d (Gaia DR3)'
        if not g.snr == g.snr:
            continue
        rec.run.add(int(g.tic), 'search.bls_snr', 'info', value=float(g.snr), threshold=f'null {g.null_snr:.1f}',
                    reason=f'TESS box fit within 0.5% of the Gaia period: {g.depth_ppm:.0f} +- {g.depth_err_ppm:.0f} ppm vs Gaia {g.gaia_depth_ppm:.0f} ppm ({g.source})',
                    signal_id=sid)
    for kind, srch, tri in (('real', S, T), ('inverted', SI, TI)):
        r2 = rec if kind == 'real' else record.Recorder('gaia-dr3-transit-candidates', tv, model, data_kind='inverted', source=SRC)
        by = {}
        for r in tri: by.setdefault(r['tic'], []).append(r)
        for tic, s in srch.items():
            if 'error' in s:
                r2.unmeasured(tic, 'search.screened', s['error']); continue
            r2.screened(tic, len(s.get('peaks', [])), max((p['sde'] for p in s.get('peaks', [])), default=None))
            kept = []
            for r in sorted(by.get(tic, []), key=lambda r: -r.get('peak', {}).get('sde', 0)):
                if 'outcomes' not in r:
                    r2.unmeasured(tic, 'verdict', r.get('error', 'vet failed')); continue
                if not above(r) or pipeline.duplicate_of(r['vet'], kept) is not None: continue
                kept.append(r['vet'])
                sid = f"P={r['vet']['P']:.5f}d"
                for gid, o, v, c in r['outcomes']:
                    t = record.PERIODIC_TEST.get(gid)
                    if t is None: continue
                    v = v if isinstance(v, (int, float)) else None
                    if o == 'pass' and v is None and c not in (None, '', 'DISABLED'): o = 'info'
                    r2.run.add(tic, t, o, value=v, threshold=str(c), signal_id=sid)
                if kind == 'real':
                    ok = all(o[1] == 'pass' for o in r['outcomes'])
                    r2.verdict(tic, sid, 'pass' if ok else ('fail' if fails(r) else 'unmeasured'),
                               'passed every cheap gate' if ok else r['verdict'])
        print(kind, r2.flush())
