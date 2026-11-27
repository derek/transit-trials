"""Step 9: write this run's results to the shared verdicts table (real + inverted). Full-frame slice: S0 is judged
against this slice's own upside-down null (SDE 8.40; frozen v1 S0 1354.10 was set on 2-min data and is reported too);
stars with no QLP light curve in sectors 27+ are recorded unmeasured.
TESScut slice 3a version: light curves from s02_tesscut.py; own null SDE 82.83 / SES 1096.86 (results/gated_T.csv, T_events.csv)."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
CUT_RATIO, CUT_DOM = 3.0, 0.6        # frozen sdb_gates_v1 S0r, S2
OWN_SDE, OWN_SES = 82.82820394792611, 1096.8566930277716   # this slice's upside-down maxima (results/gated_T.csv, T_events.csv)
CUT_SDE, CUT_SES = OWN_SDE, OWN_SES
V1_SDE = 1354.10
MODEL = os.environ.get('TT_MODEL', 'claude-opus-5-5')
CV = f'searches/hot-subdwarfs-tesscut-s3a-2026-11-27/scripts (s02_tesscut.py 3x3 px photometry + s03_search.py/ffa_sd.py FFI cadence, riptide-ffa 0.2.7);model={MODEL}'
TV = 'sdb_gates_v1'; SAMPLE = 'hot-subdwarfs-culpan22-candidates-g145-no2min-tesscut-s3a'
g = pd.read_csv('results/gated_T.csv'); stars = pd.read_csv('results/T_stars.csv')
ev = pd.read_csv('results/T_events.csv'); ev = ev[(ev.depth <= 1.2) & (ev.npt >= 2)]
samp = pd.read_csv('sample.csv').drop_duplicates('tic').set_index('tic')
noqlp = sorted(set(samp.index) - set(stars.tic))
TESTMAP = {'S1_width': ('vet.duration', '0.9*max(2, 8.4 P^(1/3)) .. min(84 P^(1/3), 0.25 P) min box'),
           'S0r_dipbump': ('search.dip_bump_ratio', f'> {CUT_RATIO}'),
           'S2_sector_dominance': ('search.seasons', f'>= 2 sectors, none > {CUT_DOM} of signal')}
KNOWN = {  # real stars above this slice's own null (SDE 82.83) after S1-S2, judged by hand
 33743252: ('fail', 'eclipsing binary, published HW Vir (hot subdwarf + cool companion, reflection effect): orbit 0.488364 d (2 x 0.2441821 d); primary eclipse 7.97% +-0.02 vs secondary 0.26% +-0.02 in the 3x3-px aperture, every sector (scripts/s11_bls_33743252.py); HW Vir candidate in Sahoo+2020 (MNRAS 499, 5508, table 4, P 0.4886 d) and HW Vir in 2025A&A...693A.268 (P 11.7207 h); VSX VAR P 0.488362 d'),
}
for kind, dk in (('real', 'real'), ('flip', 'inverted')):
    run = vd.Run(sample=SAMPLE, code_version=CV, threshold_version=TV, data_kind=dk,
                 source='searches/hot-subdwarfs-tesscut-s3a-2026-11-27/data/')
    gk = g[g.kind == kind]
    for st in stars.itertuples():
        tic = int(st.tic); gaia = samp.GaiaEDR3.get(tic)
        if not np.isfinite(st.nsec) or st.nsec == 0:
            run.add(tic, 'search.screened', 'unmeasured', reason='no usable TESScut sector (fewer than 1000 good points or non-positive background-subtracted flux)'); continue
        run.add(tic, 'search.screened', 'info', value=st.nsec, reason='sectors searched (TESScut 3x3-px photometry, 10-min/200-s, FFA 0.05-5 d)', gaia_dr3=gaia)
        p = gk[gk.tic == tic]
        if len(p):
            ok = p[p.ff_outcome == 'pass']
            if len(ok):
                b = ok.sort_values('sde').iloc[-1]; sig = f'P={b.P:.5f}d'
                for t, (tn, th) in TESTMAP.items():
                    v = {'S1_width': b.width_min, 'S0r_dipbump': b.ratio, 'S2_sector_dominance': b.dom}[t]
                    run.add(tic, tn, 'pass', value=v, threshold=th, signal_id=sig)
                run.add(tic, 'search.sde', 'pass' if b.sde > CUT_SDE else 'fail', value=b.sde,
                        threshold=f'> {CUT_SDE:.2f} (own FFI null max after gates; frozen 2-min v1 {V1_SDE})', signal_id=sig)
                if kind == 'real' and b.sde > OWN_SDE:
                    run.add(tic, 'vet.odd_even', 'fail', value=0.26 / 7.97, threshold='odd and even depths equal within 3 sigma',
                            signal_id=sig, reason='odd 7.97% vs even 0.26% +- 0.02 (astropy BLS stats, sectors 33-109)')
                    run.add(tic, 'novelty.known_object', 'info', signal_id=sig, reason='published HW Vir binary: Sahoo+2020 table 4 (HW Vir candidate, P 0.4886 d), 2025A&A...693A.268 (HW Vir, P 11.7207 h); VSX Gaia DR3 VAR P 0.488362 d; ATO J093.1971-17.6751')
                    run.add(tic, 'verdict', KNOWN[tic][0], reason=KNOWN[tic][1], signal_id=sig)
            else:
                b = p.sort_values('rank').iloc[0]; sig = f'P={b.P:.5f}d'
                tn, th = TESTMAP[b.first_fail]
                v = {'S1_width': b.width_min, 'S0r_dipbump': b.ratio, 'S2_sector_dominance': b.dom}[b.first_fail]
                run.add(tic, tn, b.ff_outcome, value=v, threshold=th, signal_id=sig, reason='first failed gate of best peak')
        e = ev[(ev.tic == tic) & (ev.kind == kind)]
        if len(e):
            x = e.sort_values('ses').iloc[-1]
            run.add(tic, 'search.ses', 'pass' if x.ses > CUT_SES else 'fail', value=x.ses, threshold=f'> {CUT_SES} (null max)', signal_id=f't={x.tmid:.4f}')
    for tic in noqlp:
        run.add(int(tic), 'search.screened', 'unmeasured', reason='no TESScut light curve made')
    run.flush(); print(kind, run.run_id, getattr(run, 'written', ''))
