"""Step 9: write this run's results to the shared verdicts table (real + inverted). Full-frame slice: S0 is judged
against this slice's own upside-down null (SDE 8.40; frozen v1 S0 1354.10 was set on 2-min data and is reported too);
stars with no QLP light curve in sectors 27+ are recorded unmeasured."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
CUT_RATIO, CUT_DOM = 3.0, 0.6        # frozen sdb_gates_v1 S0r, S2
OWN_SDE, OWN_SES = 8.399569331177872, 263.602823   # this slice's upside-down maxima (results/gated_F.csv, F_events.csv)
CUT_SDE, CUT_SES = OWN_SDE, OWN_SES
V1_SDE = 1354.10
MODEL = os.environ.get('TT_MODEL', 'claude-opus-5-5')
CV = f'searches/hot-subdwarfs-ffi-s1-2026-11-27/scripts (s03_search.py+ffa_sd.py FFI cadence, riptide-ffa 0.2.7);model={MODEL}'
TV = 'sdb_gates_v1'; SAMPLE = 'hot-subdwarfs-culpan22-candidates-g145-no2min-qlp-ffi'
g = pd.read_csv('results/gated_F.csv'); stars = pd.read_csv('results/F_stars.csv')
ev = pd.read_csv('results/F_events.csv'); ev = ev[(ev.depth <= 1.2) & (ev.npt >= 2)]
samp = pd.read_csv('sample.csv').drop_duplicates('tic').set_index('tic')
noqlp = sorted(set(samp.index) - set(stars.tic))
TESTMAP = {'S1_width': ('vet.duration', '0.9*max(2, 8.4 P^(1/3)) .. min(84 P^(1/3), 0.25 P) min box'),
           'S0r_dipbump': ('search.dip_bump_ratio', f'> {CUT_RATIO}'),
           'S2_sector_dominance': ('search.seasons', f'>= 2 sectors, none > {CUT_DOM} of signal')}
KNOWN = {  # real stars above this slice's own null (SDE 8.40) after S1-S2, judged by hand
 155486257: ('fail', 'eclipsing binary: orbit 1.190643 d, primary 1.31% and secondary 0.71% eclipses (results/tic155486257_refine.txt); not in VSX/Gaia EB/TOI/TCE; Gaia RUWE 7.8; which star it is on not yet checked'),
 779908992: ('fail', 'noise: no dip visible in the fold at 2.349 d or 4.698 d (figures/fold_779908992.png), scattered single-sector points'),
 388903178: ('fail', 'noise: SDE 8.9 just above the null 8.40, fold flat to 0.02% (figures/fold_388903178.png)'),
}
for kind, dk in (('real', 'real'), ('flip', 'inverted')):
    run = vd.Run(sample=SAMPLE, code_version=CV, threshold_version=TV, data_kind=dk,
                 source='searches/hot-subdwarfs-s2b-2026-11-27/data/')
    gk = g[g.kind == kind]
    for st in stars.itertuples():
        tic = int(st.tic); gaia = samp.GaiaEDR3.get(tic)
        if not np.isfinite(st.nsec) or st.nsec == 0:
            run.add(tic, 'search.screened', 'unmeasured', reason='no usable QLP sector (fewer than 1000 good points)'); continue
        run.add(tic, 'search.screened', 'info', value=st.nsec, reason='sectors searched (QLP FFI 10-min/200-s KSPSAP/DET_FLUX, FFA 0.05-5 d)', gaia_dr3=gaia)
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
        run.add(int(tic), 'search.screened', 'unmeasured', reason='no QLP or TESS-SPOC full-frame light curve in sectors 27+ (TESScut photometry needed)')
    if kind == 'real':
        run.add(236629800, 'novelty.known_object', 'fail', signal_id='P=0.21050d', reason='0.42099 d = 1/4 of ASASSN-V J210009.26+322304.1 (EA, 1.6842 d, VSX), 66 arcsec away: light from the neighbour in the QLP aperture; best peak failed S1 anyway')
    run.flush(); print(kind, run.run_id, getattr(run, 'written', ''))
