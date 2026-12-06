"""One verdicts row per star and test (shared table, /mnt/project-files/shared-data/verdicts)."""
import sys, json, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
N = {d['tic']: d for d in json.load(open('data/numbers.json'))}
G = json.load(open('data/gates_v9.json'))
run = vd.Run(sample='gaia-dr4-troi-unlisted-rows47-62', threshold_version='periodic_gates_v9',
             code_version='searches/TTS-0200/scripts;diplo=0.7.2;model=claude-opus-5-5', source='searches/TTS-0200')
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
V = {106734003: ('fail', 'P=8.1435d', 'dips at Gaia period (fold S/N 34.7 vs 9.7 upside down) but already on a published TESS list (T16 Roth+2026, P=8.1423 d): not new; fails v9 G1_oot (3.77 vs 3) and G3_size (8.7 vs 8): unconfirmed signal, known elsewhere'),
     343804430: ('fail', 'P=1.7432d', 'dips at Gaia period (fold S/N 52.1 vs 15.6), no second dip, odd/even 0.3 sigma; fails v9 G1_oot (53.8 vs 3) and G3_size (14.5 vs 8): unconfirmed signal'),
     462737661: ('fail', 'P=2.9000d', 'fold at Gaia period 19.7 vs 11.0 upside down (under the 2x rule); fails v9 G1_oot (8.2), G1_single (0.31) and G3_size (13.7): not counted as a dip'),
     191489289: ('fail', 'P=0.6240d', 'strong 0.624 d signal (1.7% from Gaia P/3) fails G1_oot (83) and G1_echo (spin harmonic): star variability; no dip at Gaia period'),
     95249565: ('fail', 'P=7.9990d', '7.999 d peak (1.5x Gaia P) fails G1_sec (3.6 sigma), G1_single and G3_size; no dip at Gaia period (fold 4.5 vs 6.1 upside down)')}
for tic, d in N.items():
    if d['status'] != 'measured': run.add(tic, 'verdict', 'unmeasured', reason='never observed by TESS (no sectors), no light curve'); continue
    if tic in V: run.add(tic, 'verdict', V[tic][0], reason=V[tic][2], signal_id=V[tic][1])
    else: run.add(tic, 'verdict', 'fail', reason='no dip at Gaia period or simple ratios', signal_id=f"P={d['gaiaP']}d (Gaia)")
run.flush(); print('ok', run.run_id if hasattr(run, 'run_id') else '')
