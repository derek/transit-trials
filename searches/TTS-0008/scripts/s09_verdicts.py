"""Step 9: write this run's results to the shared verdicts table (real + inverted)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
CUT_SDE, CUT_RATIO, CUT_DOM, CUT_SES = 106.52, 3.0, 0.6, 312.0
CV = 'discovery-tess-planets/white-dwarfs/scripts (s03_search.py+ffa.py, riptide-ffa 0.2.7);model=claude-opus-5-5'
TV = 'wd-gates-v1'
SAMPLE = 'white-dwarfs-gf21-g17-2min'
g = pd.read_csv('results/gated_A_B.csv')
stars = pd.concat([pd.read_csv(f'results/{t}_stars.csv') for t in 'AB'])
ev = pd.concat([pd.read_csv(f'results/{t}_events.csv') for t in 'AB']); ev = ev[(ev.depth <= 1.2) & (ev.npt >= 2)]
samp = pd.read_csv('wd_sample.csv').drop_duplicates('tic').set_index('tic')
TESTMAP = {'W1_width': ('vet.duration', '2.8*P^(1/3)..60 min box'), 'W0r_dipbump': ('search.dip_bump_ratio', f'> {CUT_RATIO}'),
           'W2_sector_dominance': ('search.seasons', f'>= 2 sectors, none > {CUT_DOM} of signal')}
FINAL = {  # survivors of W0-W2 (real), each checked by hand: reason for the kill
 267574918: ('novelty.known_object', 'WD 1856+534 b (TOI 1690.01), known transiting giant planet; recovered blind P=1.40794 d'),
 124573902: ('novelty.known_object', 'TOI 7388.01 (WT 1814), known; IR excess suggests a stellar/brown-dwarf companion'),
 60040774: ('novelty.known_object', 'known eclipsing WD + M dwarf (Priyatikanto+2022; Cavalier+2026)'),
 408253347: ('novelty.known_object', 'SDSS J0110+1326, known eclipsing DA+M4 binary (VSX EA/WD P=0.332687 d); 20-min eclipse needs a ~0.2 Rsun companion'),
 951282189: ('novelty.known_object', 'EC 12250-3026, known EA/WD (VSX P=0.1235 d; our peak is 2x)'),
 389926045: ('novelty.known_object', 'blend: RR Lyrae WISE J104015.5-655311 at 39" (VSX P=0.325265 d; our 0.21688 d = 2/3 of it); secondary 28 sigma; CROWDSAP 0.07'),
 1911836812: ('novelty.known_object', 'blend: known EB Gaia DR3 4308535961026235520 nearby (VSX P=0.5525 d = 2x ours); odd/even 89 sigma'),
 242743019: ('pixel.host', 'background EB: dimming centroid 28" from WD, 1.1" from Gaia DR3 4194230182403940352 (G 15.3); secondary 36 sigma; eclipse 40+ min'),
 394131772: ('pixel.host', 'background EB: dimming centroid 22" from WD, 0.3" from Gaia DR3 2141467159030730880 (G 17.0); V-shaped ~2.7 h dip, odd/even 4.4 sigma'),
}
for kind, dk in (('real', 'real'), ('flip', 'inverted')):
    run = vd.Run(sample=SAMPLE, code_version=CV, threshold_version=TV, data_kind=dk,
                 source='discovery-tess-planets/white-dwarfs/results/')
    gk = g[g.kind == kind]
    for st in stars.itertuples():
        tic = int(st.tic); gaia = samp.GaiaEDR3.get(tic)
        if not np.isfinite(st.nsec) or st.nsec == 0:
            run.add(tic, 'search.screened', 'unmeasured', reason='no usable 2-min sector'); continue
        run.add(tic, 'search.screened', 'info', value=st.nsec, reason='sectors searched (2-min SPOC PDCSAP)', gaia_dr3=gaia)
        p = gk[gk.tic == tic]
        if not len(p): continue
        ok = p[p.ff_outcome == 'pass']
        if len(ok):
            b = ok.sort_values('sde').iloc[-1]; sig = f'P={b.P:.5f}d'
            for t, (tn, th) in TESTMAP.items():
                v = {'W1_width': b.width_min, 'W0r_dipbump': b.ratio, 'W2_sector_dominance': b.dom}[t]
                run.add(tic, tn, 'pass', value=v, threshold=th, signal_id=sig)
            run.add(tic, 'search.sde', 'pass' if b.sde > CUT_SDE else 'fail', value=b.sde, threshold=f'> {CUT_SDE} (null max after gates)', signal_id=sig)
            if kind == 'real' and b.sde > CUT_SDE:
                tn, why = FINAL[tic]
                run.add(tic, tn, 'fail', reason=why, signal_id=sig)
                run.add(tic, 'verdict', 'fail', reason=why, signal_id=sig)
        else:
            b = p.sort_values('rank').iloc[0]; sig = f'P={b.P:.5f}d'
            tn, th = TESTMAP[b.first_fail]
            v = {'W1_width': b.width_min, 'W0r_dipbump': b.ratio, 'W2_sector_dominance': b.dom}[b.first_fail]
            run.add(tic, tn, b.ff_outcome, value=v, threshold=th, signal_id=sig, reason='first failed gate of best peak')
        e = ev[(ev.tic == tic) & (ev.kind == kind)]
        if len(e):
            x = e.sort_values('ses').iloc[-1]
            run.add(tic, 'search.ses', 'pass' if x.ses > CUT_SES else 'fail', value=x.ses, threshold=f'> {CUT_SES} (null max)', signal_id=f't={x.tmid:.4f}')
    run.flush(); print(kind, run.run_id, run.written)
