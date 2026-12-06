"""One verdicts row per star and test (shared table, /mnt/project-files/shared-data/verdicts)."""
import sys, json, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
N = {d['tic']: d for d in json.load(open('data/numbers.json'))}
G = json.load(open('data/gates_v9.json'))
run = vd.Run(sample='gaia-dr4-troi-unlisted-rows63-78', threshold_version='periodic_gates_v9',
             code_version='searches/TTS-0201/scripts;diplo=0.7.2;model=claude-opus-5-5', source='searches/TTS-0201')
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
V = {263104481: ('fail', 'P=5.4330d', 'dips at Gaia period (fold S/N 33.2 vs 6.4 upside down), ~2% deep on a 1.45 Rsun star; fails v9 G1_sec (4.7 sigma) and G3_size (21 vs 8): unconfirmed signal, likely eclipsing pair; FFI report unmeasured (MAST down)'),
     63526031: ('fail', 'P=4.0125d', 'dips at Gaia period (fold S/N 15.8 vs 4.7) but already on a published TESS list (T16 Roth+2026, P=4.0158 d): not new; fails v9 G0b_known, G1_oot (4.56 vs 3) and G3_size (11.3 vs 8): unconfirmed signal, known elsewhere'),
     332154665: ('fail', 'P=3.9486d', 'dips at Gaia period (fold S/N 34.4 vs 9.9), ~1% deep, odd/even 2.4 sigma; fails v9 G1_oot (7.6 vs 3) and G3_size (16.7 vs 8): unconfirmed signal; FFI report unmeasured (MAST down)'),
     402792725: ('fail', 'P=2.7475d', 'strong 2.7475 d signal (0.9% off 2/3 of Gaia P, fold there not significant) fails G1_oot (22.7) and G3_size (14.2); no dip at Gaia period'),
     268778755: ('fail', 'P=2.9240d', 'strong 2.924 d signal (not a simple ratio of Gaia P) fails G1_oot (22.1) and G3_size (50); no dip at Gaia period'),
     253838865: ('fail', 'P=2.4879d', 'strong 2.488 d signal (not a simple ratio of Gaia P) fails G1_oot (11.1) and G3_size (17.9); no dip at Gaia period'),
     285060655: ('fail', 'P=1.0774d', 'strong 1.077 d variability fails G1_sec (118), G1_oot (690), G1_rot and G3_size; no dip at Gaia period')}
for tic, d in N.items():
    if d['status'] != 'measured': run.add(tic, 'verdict', 'unmeasured', reason='no light curve'); continue
    if tic in V: run.add(tic, 'verdict', V[tic][0], reason=V[tic][2], signal_id=V[tic][1])
    else: run.add(tic, 'verdict', 'fail', reason='no dip at Gaia period or simple ratios', signal_id=f"P={d['gaiaP']}d (Gaia)")
run.flush(); print('ok', run.run_id if hasattr(run, 'run_id') else '')
