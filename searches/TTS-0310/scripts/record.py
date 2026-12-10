"""Verdicts rows for Q-0122 (TTS-0310): one row per star and test. Run from searches/TTS-0310 after the other scripts."""
import sys, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
d = pd.read_csv('data/vet20_step1.csv'); ti = pd.read_csv('data/tic_info.csv').set_index('tic')
pr = pd.read_csv('data/prsa_check.csv').set_index('tic'); to = pd.read_csv('data/tce_offsets.csv').set_index('tic')
run = vd.Run(sample='Q-0122-tilt-mismatch-top20', threshold_version='none (catalogue checks, no cutoff changed)',
             code_version='diplo 0.20.1 (hunt) / TTS-0310 scripts / claude-sonnet-5-5')
for r in d.itertuples():
    sid = 'P=%.4fd' % r.toi_P
    run.add(r.tic, 'search.screened', 'pass', value=1, threshold='Gaia tilt mismatch lead (TTS-0269 rule)', signal_id=sid)
    if r.tfopwg == 'FP' or r.tfopwg == 'CP': run.add(r.tic, 'novelty.known_object', 'fail', reason='TFOPWG disposition %s (ExoFOP 2026-12-08)' % r.tfopwg, signal_id=sid)
    elif pr.loc[r.tic, 'prsa'] == 'listed' and pr.loc[r.tic, 'same_period']: run.add(r.tic, 'novelty.known_object', 'fail', reason='listed eclipsing binary at same period (Prsa+2022)', signal_id=sid)
    elif 'T16' in str(r.known_names): run.add(r.tic, 'novelty.known_object', 'fail', reason='already on T16 Roth+2026 list', signal_id=sid)
    else: run.add(r.tic, 'novelty.known_object', 'pass', reason='no FP label, not in Prsa+2022 at this period; TFOPWG=%s' % r.tfopwg, signal_id=sid)
    has2 = isinstance(r.other_gaia_solutions, str) and r.other_gaia_solutions != ''
    if has2: run.add(r.tic, 'gaia.companion', 'pass', reason='second Gaia solution gives the same tilt (same orbit, not an independent check)', signal_id=sid)
    else: run.add(r.tic, 'gaia.companion', 'unmeasured', reason='only one Gaia solution for this star', signal_id=sid)
    t = to.loc[r.tic]
    if t.n_tce == 0: run.add(r.tic, 'spoc.centroid', 'unmeasured', reason='no SPOC TCE at the TOI period (2-min targets only)', signal_id=sid)
    elif t.offset_sigma >= 3: run.add(r.tic, 'spoc.centroid', 'fail', value=float(t.offset_sigma), threshold='< 3 sigma', reason='SPOC difference image puts the dip %.1f arcsec from the target' % t.offset_arcsec, signal_id=sid)
    else: run.add(r.tic, 'spoc.centroid', 'pass', value=float(t.offset_sigma), threshold='< 3 sigma', signal_id=sid)
    run.add(r.tic, 'pixel.host', 'unmeasured', reason='own pixel test not run in this slice (queued)', signal_id=sid)
    run.add(r.tic, 'fpp.triceratops', 'unmeasured', reason='TRICERATOPS never runs in an hourly hunt (rule 5), queued in Q-0107', signal_id=sid)
    run.add(r.tic, 'novelty.literature', 'unmeasured', reason='ADS unreachable from the container; SIMBAD paper links read (data/simbad_lit.json); not a full-text search', signal_id=sid)
run.flush(); print('rows written')
