"""One verdicts row per star and test (shared table, /mnt/project-files/shared-data/verdicts)."""
import sys, json, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
N = {d['tic']: d for d in json.load(open('data/numbers.json'))}
G = json.load(open('data/gates_v9.json'))
run = vd.Run(sample='gaia-dr4-troi-unlisted-rows31-46', threshold_version='periodic_gates_v9',
             code_version='searches/TTS-0198/scripts;diplo=0.6.0;model=claude-opus-5-5', source='searches/TTS-0198')
for tic, d in N.items():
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
V = {87433458: ('fail', 'P=1.6155d', 'secondary eclipse at half phase 1,220+-180 ppm (DIPLO G1_sec 6.8 sigma), giant-sized: eclipsing pair likely'),
     210523180: ('fail', 'P=4.2739d', 'fails DIPLO v9 G1_oot (4.13 vs 3) and G3_size (10.3 vs 8); no secondary, odd/even 2.7 sigma: lead only (unconfirmed signal)'),
     205067995: ('fail', 'P=2.3476d', 'one sector only (G1_seasons), giant-sized, not at Gaia period: unconfirmed signal'),
     93622019: ('fail', 'P=2.1233d', 'known case Goliath (TTC-0023, Vetted); here on QLP fails G1_oot and G3_size: known-answer check of this run, case verdict unchanged')}
for tic, d in N.items():
    if tic in V: run.add(tic, 'verdict', V[tic][0], reason=V[tic][2], signal_id=V[tic][1])
    else: run.add(tic, 'verdict', 'fail', reason='no dip at Gaia period or simple ratios', signal_id=f"P={d['gaiaP']}d (Gaia)")
run.flush(); print('ok', run.run_id if hasattr(run, 'run_id') else '')
