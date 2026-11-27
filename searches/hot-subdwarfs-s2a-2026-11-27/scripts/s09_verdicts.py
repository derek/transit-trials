"""Step 9: write this run's results to the shared verdicts table (real + inverted)."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
CUT_SDE, CUT_RATIO, CUT_DOM, CUT_SES = 1354.10, 3.0, 0.6, 727.74   # frozen sdb_gates_v1 (stricter than this slice's own null: SDE 215.05, SES 313.91)
OWN_SDE = 215.0473457837767
MODEL = os.environ.get('TT_MODEL', 'claude-opus-5-5')
CV = f'searches/hot-subdwarfs-s2a-2026-11-27/scripts (s03_search.py+ffa_sd.py, riptide-ffa 0.2.7);model={MODEL}'
TV = 'sdb_gates_v1'; SAMPLE = 'hot-subdwarfs-culpan22-known-g145-155-2min'
g = pd.read_csv('results/gated_B.csv'); stars = pd.read_csv('results/B_stars.csv')
ev = pd.read_csv('results/B_events.csv'); ev = ev[(ev.depth <= 1.2) & (ev.npt >= 2)]
samp = pd.read_csv('sdb_sample.csv').drop_duplicates('tic').set_index('tic')
TESTMAP = {'S1_width': ('vet.duration', '0.9*max(2, 8.4 P^(1/3)) .. min(84 P^(1/3), 0.25 P) min box'),
           'S0r_dipbump': ('search.dip_bump_ratio', f'> {CUT_RATIO}'),
           'S2_sector_dominance': ('search.seasons', f'>= 2 sectors, none > {CUT_DOM} of signal')}
KNOWN = {  # real stars above this slice's own null (SDE 215.05) after S1-S2; each matches a catalogued period (n/m)
 99641129: 'HS 0705+6700 = V470 Cam: known HW Vir eclipsing sdB+dM, P=0.09565 d (VSX; Kupfer+2015; Barlow+2022; Wang+2023)',
 455206965: 'SDSS J082053.53+000843.4: known HW Vir eclipsing sdB+brown dwarf, P=0.0960 d (VSX; Kupfer+2015; Schaffenroth+2019)',
 264749962: 'LAMOST J071857.66+073913.2: known HW Vir, P=0.08446 d (VSX; Schaffenroth+2019; Wang+2023)',
 423311936: 'A 46 = V477 Lyr: known eclipsing planetary-nebula nucleus, P=0.4717 d (VSX; Barlow+2022; ours = 1/4)',
 91035708: 'BPS CS 22943-177: SPOC TCEs at 0.4631 d (ours = 1/2); VSX lists P=0.0352 d; not in the binary lists checked',
 259864042: 'EC 02406-6908: VSX P=0.4608 d, SPOC TCEs (ours = 1/4)',
 356085716: 'PG 1628+181: ZTF HW Vir P=0.3093 d (Wang+2023; ours = 1/3)',
 179034615: 'EC 04147-2518: VSX P=0.6622 d, SPOC TCEs (ours = 1/4)',
 333419799: 'HS 2333+3927 = V681 And: known reflection-effect sdB+dM, P=0.1718 d (VSX; Kupfer+2015; ours = 1/2)',
}
for kind, dk in (('real', 'real'), ('flip', 'inverted')):
    run = vd.Run(sample=SAMPLE, code_version=CV, threshold_version=TV, data_kind=dk,
                 source='searches/hot-subdwarfs-s2a-2026-11-27/data/')
    gk = g[g.kind == kind]
    for st in stars.itertuples():
        tic = int(st.tic); gaia = samp.GaiaEDR3.get(tic)
        if not np.isfinite(st.nsec) or st.nsec == 0:
            run.add(tic, 'search.screened', 'unmeasured', reason='no usable 2-min sector'); continue
        run.add(tic, 'search.screened', 'info', value=st.nsec, reason='sectors searched (2-min SPOC PDCSAP, FFA 0.05-5 d)', gaia_dr3=gaia)
        p = gk[gk.tic == tic]
        if len(p):
            ok = p[p.ff_outcome == 'pass']
            if len(ok):
                b = ok.sort_values('sde').iloc[-1]; sig = f'P={b.P:.5f}d'
                for t, (tn, th) in TESTMAP.items():
                    v = {'S1_width': b.width_min, 'S0r_dipbump': b.ratio, 'S2_sector_dominance': b.dom}[t]
                    run.add(tic, tn, 'pass', value=v, threshold=th, signal_id=sig)
                run.add(tic, 'search.sde', 'pass' if b.sde > CUT_SDE else 'fail', value=b.sde,
                        threshold=f'> {CUT_SDE} (null max after gates)', signal_id=sig)
                if kind == 'real' and b.sde > OWN_SDE:
                    run.add(tic, 'novelty.known_object', 'fail', reason=KNOWN[tic], signal_id=sig)
                    run.add(tic, 'verdict', 'fail', reason='already known: ' + KNOWN[tic], signal_id=sig)
            else:
                b = p.sort_values('rank').iloc[0]; sig = f'P={b.P:.5f}d'
                tn, th = TESTMAP[b.first_fail]
                v = {'S1_width': b.width_min, 'S0r_dipbump': b.ratio, 'S2_sector_dominance': b.dom}[b.first_fail]
                run.add(tic, tn, b.ff_outcome, value=v, threshold=th, signal_id=sig, reason='first failed gate of best peak')
        e = ev[(ev.tic == tic) & (ev.kind == kind)]
        if len(e):
            x = e.sort_values('ses').iloc[-1]
            run.add(tic, 'search.ses', 'pass' if x.ses > CUT_SES else 'fail', value=x.ses, threshold=f'> {CUT_SES} (null max)', signal_id=f't={x.tmid:.4f}')
    run.flush(); print(kind, run.run_id, getattr(run, 'written', ''))
