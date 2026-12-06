"""One verdicts row per star and test (shared table, /mnt/project-files/shared-data/verdicts)."""
import sys, json, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
N = {d['tic']: d for d in json.load(open('data/numbers.json'))}
G = json.load(open('data/gates_v10.json'))
run = vd.Run(sample='gaia-dr4-troi-unlisted-rows111-126', threshold_version='periodic_gates_v10',
             code_version='searches/TTS-0205/scripts;diplo=0.8.0;model=claude-opus-5-5', source='searches/TTS-0205')
for tic, d in N.items():
    if d['status'] != 'measured':
        run.add(tic, 'search.screened', 'unmeasured', reason=d['status'][:200]); continue
    run.add(tic, 'search.screened', 'pass', value=d['span_d'], threshold='light curve exists', reason=f"{d['source']} {d['span_d']} d")
    sid = f"P={d['gaiaP']}d (Gaia)"
    dip = d['fold_at_gaia_real'] >= 7 and d['fold_at_gaia_real'] > 2 * d['fold_at_gaia_inverted']
    run.add(tic, 'novelty.ephem_match', 'pass' if dip else 'fail', value=d['fold_at_gaia_real'],
            threshold='fold S/N >= 7 and > 2x upside down', signal_id=sid, reason=f"upside down {d['fold_at_gaia_inverted']}")
    run.add(tic, 'search.injection_recovery', 'pass' if d['fake_found'] else 'fail', value=int(d['fake_found']),
            threshold='2000 ppm 3.3 d fake recovered', signal_id='fake P=3.3d')
    run.add(tic, 'search.null_flip', 'pass', value=d['fold_at_gaia_inverted'], threshold='upside-down fold recorded', signal_id=sid)
for g in G:
    if g.get('invert') or 'peak' not in g: continue
    P = g['peak']['P']; sid = f'P={P:.4f}d'
    for o in g['outcomes']:
        test = {'G1_sec': 'vet.secondary', 'G1_oot': 'vet.oot_chi2', 'G3_size': 'vet.size', 'G1_seasons': 'vet.season_snr'}.get(o[0])
        if test and o[1] in ('pass', 'fail', 'unmeasured'):
            run.add(g['tic'], test, o[1], value=o[2] if o[1] != 'unmeasured' else None, threshold=o[3], signal_id=sid)
V = {373806689: ('unmeasured', 'P=2.5537d', 'dips at Gaia period (fold S/N 12.9 vs 3.1), ~2,400 ppm every 2.5537 d, odd/even 0.7 sigma, no half-cycle dip; passes every v10 cheap test (TESScut photometry); deep tests, pixel, TRICERATOPS and literature not run (time box): follow-up queued'),
     120592592: ('unmeasured', 'P=3.4196d', 'dips at Gaia period (fold S/N 16.9 vs 4.6), ~1,900 ppm every 3.4196 d, odd/even 0.5 sigma, no half-cycle dip; passes every v10 cheap test (TESScut photometry); deep tests, pixel, TRICERATOPS and literature not run (time box): follow-up queued'),
     121931822: ('unmeasured', 'P=3.9376d', 'dips at Gaia period (fold S/N 17.9 vs 5.2), ~2,400 ppm every 3.939 d, odd/even 0.9 sigma; top peak fails only G3_size (8.1 vs 8, borderline), a neighbouring peak passes all; deep tests not run (time box): follow-up queued'),
     388560514: ('fail', 'P=2.7554d', 'dips at Gaia period (fold S/N 16.3 vs 4.9), ~0.9%; fails G3_size (11.5); hand odd/even 2.4 sigma (7,980 vs 10,910 ppm): giant-sized, maybe a pair'),
     131498839: ('fail', 'P=1.926d', 'dips every 1.93 d = half Gaia period (fold S/N 38.4), ~1.3%; at Gaia period equal dips at both half-cycles; fails G1_sec, G1_oot, G3_size (14.3): eclipsing-pair-like'),
     452932652: ('fail', 'P=1.3708d', 'dips at Gaia period (fold S/N 63.4), ~1.4%; already on a published list at 1.37041 d (known.for_star): fails G0b_known, G3_size (18.0): not new'),
     358463507: ('fail', 'P=2.7132d', 'dips at Gaia period (fold S/N 16.0 vs 0.4), ~900 ppm; already on a published list at 2.7143 d (known.for_star): fails G0b_known, G1_oot: not new'),
     400123783: ('fail', 'P=2.4553d', 'dips at Gaia period (fold S/N 7.9 vs 2.2), ~0.75%; on a published list at 2.45601 d (known.for_star); search peak weak (SDE 6.5), fails G0_stat, G1_sec, G1_oot, G3_size'),
     72182758: ('fail', 'P=3.4975d', 'dips at Gaia period (fold S/N 22.8 vs 2.8), ~1,500 ppm; fails G1_oot (5.0 vs 3); hand odd/even 2.6 sigma (1,348 vs 1,712 ppm)')}
for tic, d in N.items():
    if d['status'] != 'measured': run.add(tic, 'verdict', 'unmeasured', reason='no light curve'); continue
    if tic in V: run.add(tic, 'verdict', V[tic][0], reason=V[tic][2], signal_id=V[tic][1])
    else: run.add(tic, 'verdict', 'fail', reason='no dip at Gaia period or simple ratios', signal_id=f"P={d['gaiaP']}d (Gaia)")
for tic, sid in ((373806689, 'P=2.5537d'), (120592592, 'P=3.4196d'), (121931822, 'P=3.9376d')):
    for t in ('pixel.host', 'fpp.triceratops'): run.add(tic, t, 'unmeasured', reason='not run in this hourly run (time box); queued in the ledger; never a pass', signal_id=sid)
run.flush(); print('ok', run.run_id if hasattr(run, 'run_id') else '')
