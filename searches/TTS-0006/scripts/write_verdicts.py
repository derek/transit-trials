"""Write this hunt's rows to the shared verdicts table (real, inverted, injected)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
from detect import detect
CV = 'cbp-hunt@sha1:f942d70c1f;model=claude-opus-5-5'; TV = 'cbp_single_event_v1'; SAMPLE = 'circumbinary-cvz-ebs'
T = json.load(open('threshold.json'))
MAP = [('E1_near_gap', 'single.edge', '>= 0.25 d from a >= 3 h gap'), ('E2_common', 'single.common_mode', '< 3 other stars at > 5 sigma'),
       ('E3_binphase', 'cbp.eclipse_leftover', 'fold < 3 sigma or < 30% of depth'), ('E4_sap', 'cbp.sap_match', '0.5-2'),
       ('E5_bkg', 'single.background', '|z| < 5'), ('E6_centroid', 'single.centroid', 'z < 5')]
VERD = {55652896: "Dips are the binary's own eclipses (34.5 d), drifting in time; eclipse timing from the earlier ETV search was unreliable for this star",
        396720998: "Dips are the binary's own eclipses: true period 32.377 d, catalogue 32.271 d, so they were not masked",
        300446210: "Strictly periodic second eclipse signal (P = 5.557 d), already a SPOC TCE (300446210-02/-04), offset ~34 arcsec from target: blended eclipsing binary, not a planet",
        350618622: "Common-mode systematic: 33 of 143 sample stars dip > 3 sigma at the same time (BTJD 3062.5-3062.85), right after a data gap"}
def write(mode, kind):
    run = vd.Run(sample=SAMPLE, code_version=CV, threshold_version=TV, data_kind=kind, source=f'discovery-tess-planets/circumbinary/gated2_{mode}.csv')
    M = pd.read_csv(f'meta_{mode}.csv'); G = pd.read_csv(f'gated2_{mode}.csv'); R = detect(mode).set_index('tic')
    for m in M.itertuples():
        if isinstance(m.error, str): run.add(int(m.tic), 'search.screened', 'unmeasured', reason=('all cadences fall inside the eclipse mask' if 'zero-size' in m.error else m.error[:120])); continue
        run.add(int(m.tic), 'search.screened', 'info', value=int((G.tic == m.tic).sum()),
                reason=f'{m.n_sec} sectors, eclipse mask {m.mask_frac:.0%}; single-dip completeness ~21% at 3500-5000 ppm')
        if m.tic in R.index:
            r = R.loc[m.tic]
            run.add(int(m.tic), 'search.ses', 'pass' if r.det1 else 'fail', value=round(float(r.s1), 3), threshold=f'> {r.cut1:.2f}')
            k = max('2345', key=lambda k: r['s' + k] / r['cut' + k])
            run.add(int(m.tic), 'cbp.multi_event', 'pass' if r[['det2','det3','det4','det5']].any() else 'fail',
                    value=round(float(r['s' + k] / r['cut' + k]), 3), threshold=f'S{k} > {r["cut"+k]:.1f} (value = S/cut)')
    for e in G.itertuples():
        sid = f't={e.tc:.3f}'
        for col, test, thr in MAP:
            o = getattr(e, col); v = getattr(e, col + '_v')
            run.add(int(e.tic), test, o, value=None if not np.isfinite(v) else round(float(v), 4), threshold=thr, signal_id=sid,
                    reason='' if o != 'unmeasured' else 'too little data around the dip')
        run.add(int(e.tic), 'cbp.periodic', 'fail' if (e.E9_periodic == 'fail' or e.E9b_binary_train == 'fail') else 'pass', signal_id=sid, value=1 if e.E9_periodic=='fail' else 0)
        if mode == 'real' and e.gated and e.tic in VERD and R.loc[e.tic].detected:
            run.add(int(e.tic), 'verdict', 'fail', signal_id=sid, reason=VERD[e.tic])
    if mode == 'real':
        run.add(260128333, 'novelty.known_object', 'fail', reason='TOI-1338 b, known circumbinary planet (control). Recovered events at BTJD 1579.0, 4025.6, 3085.4 ... but S5 = 23.7 < cutoff 24.1: NOT detected by this search')
    run.flush(); print(mode, 'written')
write('real', 'real'); write('inverted', 'inverted'); write('injected', 'injected')
