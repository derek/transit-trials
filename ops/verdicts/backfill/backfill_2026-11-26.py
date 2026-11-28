"""Backfill the verdicts table from results that existed on 2026-11-26.
Reads only; never moves or edits the original files. Re-runnable: each backfill run_id is
rewritten in place (the only exception to "run files are immutable").

    python3 /mnt/project-files/shared-data/verdicts/backfill/backfill_2026-11-26.py
"""
import json, os, shutil, sys
import numpy as np, pandas as pd

sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd

P = '/mnt/project-files/'
PL = P + 'discovery-tess-planets/'
EB = P + 'discovery-tess-ebs/'
TB = P + 'discovery-third-bodies/'
CODE = 'backfill_2026-11-26.py'


def fresh(run_id, **kw):
    d = os.path.join(vd.RUNS, run_id)
    if os.path.isdir(d):
        shutil.rmtree(d)
    return vd.Run(run_id=run_id, _overwrite=True, autoflush=0, **kw)


def sig(Pd):
    return f'P={Pd:.5f}d'


def num(x):
    try:
        x = float(x)
        return None if x != x else x
    except (TypeError, ValueError):
        return None


counts = {}

# ======================================================================= planets run 1
r = fresh('backfill_planets-run1', sample='planets-run1-mdwarfs-20sec', date='2026-11-25',
          code_version='discovery-tess-planets/scripts srch3.py+triage.py+filt.py (no git)',
          threshold_version='run1-sde9', source='discovery-tess-planets/data/')
res = [json.loads(l) for l in open(PL + 'data/res_M.jsonl')]
for x in res:
    if 'peaks' in x:
        r.add(x['tic'], 'search.screened', 'info', value=len(x['peaks']),
              reason='semi-coherent box search, P 0.5-40 d, 5 peaks kept', source='data/res_M.jsonl')
    else:
        r.add(x['tic'], 'search.screened', 'unmeasured', reason=str(x.get('err', 'no peaks'))[:120],
              source='data/res_M.jsonl')
pk = pd.read_csv(PL + 'data/peaks_all.csv', keep_default_na=False)
pk['dchi'] = pk.dchi.astype(float)
ref = pk.groupby('tic').dchi.apply(lambda s: np.median(np.sort(s.values)[:3]))
pk['contrast'] = pk.dchi / pk.tic.map(ref)
top = pk[pk['rank'] == 0]
short = set(pd.read_csv(PL + 'data/shortlist.csv').tic)
for _, p in top.iterrows():
    s = sig(p.P); src = 'data/peaks_all.csv'
    r.add(p.tic, 'search.sde', 'pass' if p.sde > 9 else 'fail', value=p.sde, threshold='> 9', signal_id=s, source=src)
    ok = (p.nstrong >= 2) and (p.maxfrac < 0.8)
    r.add(p.tic, 'search.seasons', 'pass' if ok else 'fail', value=p.nstrong,
          threshold='>= 2 seasons > 15%, max frac < 0.8', reason=f'max season fraction {p.maxfrac:.2f}', signal_id=s, source=src)
    r.add(p.tic, 'novelty.known_object', 'fail' if p.known else 'pass', value=None,
          reason=(f'matches {p.known}' if p.known else 'no TOI/CTOI/planet at this period (2026-11-25 lists)'),
          signal_id=s, source=src)
    r.add(p.tic, 'search.contrast', 'pass' if p.contrast > 1.5 else 'fail', value=p.contrast, threshold='> 1.5', signal_id=s, source=src)
    r.add(p.tic, 'search.shortlist', 'pass' if p.tic in short else 'fail', signal_id=s, source='data/shortlist.csv',
          reason='' if p.tic in short else 'best peak did not pass all search cuts')
V = pd.DataFrame([json.loads(l) for f in ('vet1.jsonl', 'vet2.jsonl') for l in open(PL + 'data/' + f)])
for _, v in V.iterrows():
    s = sig(v.P); src = 'data/vet1.jsonl+vet2.jsonl (gates of scripts/filt.py)'
    if isinstance(v.get('err'), str):
        r.add(v.tic, 'vet.full_battery', 'unmeasured', reason=v.err[:120], signal_id=s, source=src); continue
    oe = abs(v.odd - v.even) / np.hypot(v.odd_e, v.even_e)
    se = v.sec05 / v.sec05_e
    rot = min(abs(v.rotP / v.P * m - 1) for m in [1, 2, .5]) < 0.01 and v.rotPow > 0.05
    ss = min(v.season_snr) if len(v.season_snr) else None
    G = [('vet.oot_chi2', v.oot_chi2, '< 3', v.oot_chi2 < 3),
         ('vet.odd_even', oe, '< 3 sigma (white-noise errors)', oe < 3),
         ('vet.secondary', se, '< 3 sigma', se < 3),
         ('vet.rotation_alias', v.rotP, 'rotation not P, 2P, P/2 (1%)', not rot),
         ('vet.single_event', v.max_ev_frac, '< 0.3', v.max_ev_frac < 0.3),
         ('vet.season_snr', ss, '> 2', ss is not None and ss > 2),
         ('vet.snr', v.snr, '> 7', v.snr > 7),
         ('vet.depth_positive', v.depth, '> 0', v.depth > 0)]
    for t, val, th, ok in G:
        r.add(v.tic, t, 'pass' if ok and val is not None else 'fail', value=val, threshold=th, signal_id=s, source=src)
    r.add(v.tic, 'vet.full_battery', 'pass' if all(g[3] for g in G) else 'fail', signal_id=s, source=src,
          reason='all 8 light-curve gates' if all(g[3] for g in G) else 'failed ' + ', '.join(g[0] for g in G if not g[3]))
# survivors: pixel tests and final verdicts (from the run 1 report, falsification and paper)
S1 = {
    38699429: ('pass', 11.718161, 'Strong sub-Neptune candidate (R ~3.1 Re, 11.72 d, habitable zone). Survived falsification and paper round 3. Not validated: on-target FPP 0.075 > 0.015.'),
    353875121: ('fail', 32.305921, 'Background eclipsing binary on Gaia DR3 2152640018233483392 at 25.5" (pixel PSF fit; SPOC TCE shows 27" offset).'),
    229479346: ('fail', 4.922714, 'Dip sits on a G=17.9 neighbour 32.7" away (pixel PSF fit).'),
    167723381: ('fail', 2.089224, 'Dip sits on a G=16.3 neighbour 49" away (pixel PSF fit).'),
    167088080: ('pass', 0.97995, 'Weak lead: ~930 ppm (~0.9 Re); 2025 sectors confirm 960+-190 ppm. Not followed up.'),
    289623211: ('pass', 2.30312, 'Weak lead: ~450 ppm (~0.7 Re); SPOC 2-min confirms at 6.2 sigma; no SPOC TCE. Not followed up.'),
}
for tic, (o, Pd, why) in S1.items():
    s = sig(Pd)
    r.add(tic, 'pixel.host', o, reason=why if o == 'fail' else 'dip on target', signal_id=s,
          source=f'data/pix_{tic}.json + run 1 report', date='2026-11-25')
    r.add(tic, 'verdict', o, reason=why, signal_id=s, source='run 1 report / memory', date='2026-11-25')
s = sig(11.718161); src = 'falsify/ and paper/numbers.md'
r.add(38699429, 'holdout.new_sectors', 'pass', reason='2025 TESScut sectors 87-98: depth 2.46+-0.13%', signal_id=s, source='run 1 report')
r.add(38699429, 'novelty.spoc_tce', 'pass', reason='no match in 133 SPOC TCE lists', signal_id=s, source='falsify/data/tce_hits.csv')
r.add(38699429, 'novelty.literature', 'pass', reason='no ADS/SIMBAD/TOI/CTOI refs (2026-11-25)', signal_id=s, source='run 1 report')
r.add(38699429, 'shape.radius_ratio', 'pass', reason='k >= 0.5 excluded at 4.7-5.9 sigma', signal_id=s, source='falsify/data/shape_kprofile.json')
r.add(38699429, 'stellar.density_match', 'pass', value=50, threshold='< 3 sigma from 42.3+-4 g/cc; b < 0.9',
      reason='transit density 50 (+6-8) vs 42.3+-4 g/cc; b = 0.23', signal_id=s, source='paper/data/tfit.json', date='2026-11-26')
r.add(38699429, 'fpp.triceratops', 'fail', value=0.075, threshold='< 0.015 to validate',
      reason='on-target FPP 0.075 (raw 0.17/0.19): candidate stands but cannot be called validated', signal_id=s,
      source='data/triceratops_run1.txt, run2.txt', date='2026-11-26')
r.add(38699429, 'pixel.centroid', 'pass', value=2.2, reason='offset (+0.4+-1.1, -2.2+-0.8)"; neighbour at 14.4" takes -0.03+-0.16 e/s',
      signal_id=s, source='falsify/data/directcen.npy, diffimg.csv')
r.flush(); counts['planets-run1'] = r.written

# run 1 null (paper round 3): 80 stars, upside-down light curves
r = fresh('backfill_planets-run1-null', sample='planets-run1-mdwarfs-20sec', date='2026-11-26', data_kind='inverted',
          code_version='paper/scripts/nullsearch.py', threshold_version='run1-sde9', source='paper/data/null_search*.jsonl')
for f in ('null_search.jsonl', 'null_search_b.jsonl'):
    for l in open(PL + 'paper/data/' + f):
        x = json.loads(l)
        if 'inv_sde' in x:
            r.add(x['tic'], 'search.sde', 'pass' if x['inv_sde'] > 9 else 'fail', value=x['inv_sde'], threshold='> 9',
                  signal_id=sig(x['inv_P']), reason='upside-down light curve: any pass here is a false alarm')
r.flush(); counts['planets-run1-null'] = r.written

# ======================================================================= planets run 2
c2 = PL + 'candidate2/data/'
FAILMAP = {'G0b not SPOC TCE': ('novelty.spoc_tce', None, 'SPOC TCE at the same period (0.3%, harmonics)'),
           'G1 OOT chi2<3': ('vet.oot_chi2', None, '< 3'),
           'G1 secondary<3sig': ('vet.secondary', 'sec_sig', '< 3 sigma'),
           'G1 SNR>7': ('vet.snr', 'snr', '> 7'),
           'G1 no single event>30%': ('vet.single_event', None, '< 0.3'),
           'G1 odd-even<3sig': ('vet.odd_even', 'oe_sig', '< 3 sigma'),
           'G1 >=2 seasons, each SNR>2': ('vet.season_snr', 'ss_min', '>= 2 seasons each > 2')}
for kind, fn, rid in (('real', 'gate_log.csv', 'backfill_planets-run2'), ('inverted', 'gate_log_inv.csv', 'backfill_planets-run2-null')):
    r = fresh(rid, sample='planets-run2-mdwarfs-10-19sec', date='2026-11-26', data_kind=kind,
              code_version='candidate2 gatelib.py (self-tested, no git)', threshold_version='run2-gates-v1',
              source='discovery-tess-planets/candidate2/data/' + fn)
    g = pd.read_csv(c2 + fn)
    if kind == 'real':
        for t in pd.read_csv(c2 + 'targets_M10.csv').ID:
            r.add(t, 'search.screened', 'info', source='candidate2/data/targets_M10.csv')
            if t not in set(g.tic):
                r.add(t, 'search.shortlist', 'fail', reason='no peak passed G0 (SDE > 9, seasons, contrast > 1.5)',
                      source='candidate2/data/shortlist10.csv')
    for _, x in g.iterrows():
        s = sig(x.P)
        r.add(x.tic, 'search.shortlist', 'pass', signal_id=s)
        r.add(x.tic, 'search.sde', 'pass', value=x.sde, threshold='> 9 (not a valid cut alone: inverted max 984)', signal_id=s)
        t, col, th = FAILMAP[x.fail]
        if t != 'novelty.spoc_tce':
            r.add(x.tic, 'novelty.spoc_tce', 'pass', reason='no SPOC TCE at this period', signal_id=s)
        r.add(x.tic, t, 'fail', value=None if col is None else x[col], threshold=th,
              reason=f'first failed gate: {x.fail}', signal_id=s)
    if kind == 'real':
        s = sig(26.11542)
        r.add(278139343, 'pixel.host', 'fail', reason='host fit puts the dip on a neighbour; SPOC TCE centroid offset 23.7+-10.5" same direction',
              signal_id=s, source='candidate2/data/hostfit.csv, diffcen.json')
        r.add(278139343, 'stellar.density_match', 'fail', reason='grazing b ~1 with transit density far below the measured star',
              signal_id=s, source='candidate2/data/fit_278139343.json')
        r.add(278139343, 'verdict', 'fail', reason='Background eclipsing binary (dip on a neighbour; density mismatch). Was already a SPOC TCE.',
              signal_id=s, source='candidate2/PROCESS_NOTES.md')
    r.flush(); counts[rid] = r.written

# ======================================================================= single-transit run
st = PL + 'single-transit/data/'
CODEMAP = {'K0': ('novelty.known_object', None, 'star not a TOI/CTOI host'), 'K1': ('novelty.spoc_tce', None, 'no TCE transit within 0.3 d'),
           'C0': ('single.metrics', None, 'computable'), 'C1': ('single.common_mode', 'cm_p', 'p >= 0.01'),
           'C2': ('single.coverage', 'cov_in', '>= 0.7 in, >= 0.6 each side'), 'C3': ('single.edge', 'edge_d', '>= 0.5 d'),
           'C4': ('single.quality_flags', 'n_badflag', '0 within 0.1 d'), 'C5': ('single.background', 'bkg_z', '|z| < 4'),
           'C6': ('single.centroid', 'cen_z', 'z < 5'), 'C7': ('single.symmetry', 'asym_z', 'not (> 3 sigma and > 30%)'),
           'C8': ('single.bump', 'bump_max', 'not (2 bins > 4 or 1 bin > 6 sigma)'), 'C9': ('single.local_depth', 'dep_z', '>= 5 sigma'),
           'C10': ('single.quiet_star', 'var_ratio', '< 2.5'), 'P1': ('vet.size', 'Rp', '< 24 Re'), 'P2': ('vet.duration', 'pmin', '< 3000 d')}
a = pd.read_csv(st + 'triage_all.csv')
A1 = pd.read_csv(st + 'triage_A1.csv')
a1 = {(x.tic, x.run, round(x.t, 3)): x for _, x in A1.iterrows()}
for kind, rid in (('dip', 'backfill_single-transit'), ('inv', 'backfill_single-transit-null')):
    r = fresh(rid, sample='single-transit-sunlike', date='2026-11-26', data_kind='real' if kind == 'dip' else 'inverted',
              code_version='single-transit/scripts (self-tested 21/21, no git)', threshold_version='st-v1-ses30.9',
              source='discovery-tess-planets/single-transit/data/triage_all.csv')
    if kind == 'dip':
        for t in pd.read_csv(st + 'targets.csv', usecols=['ID']).ID:
            r.add(t, 'search.screened', 'info', reason='single-event box search, 2-15 h', source='single-transit/data/targets.csv')
    for _, x in a[a.run == kind].iterrows():
        s = f't={x.t:.3f}BTJD s{int(x.sector)}'
        code = x.fail.split(' ')[0]
        if code == 'PASS':
            r.add(x.tic, 'single.auto_gates', 'pass', value=x.ses, signal_id=s)
            r.add(x.tic, 'search.ses', 'pass' if x.ses > 30.9 else 'fail', value=x.ses, threshold='> 30.9 (null max after gates)', signal_id=s)
            k = (x.tic, x.run, round(x.t, 3))
            if k in a1:
                y = a1[k]
                r.add(x.tic, 'single.asteroid', 'pass' if y.A1 == 'PASS' else ('unmeasured' if y.A1 not in ('PASS', 'FAIL') else 'fail'),
                      reason=str(y.ast) if y.ast == y.ast else '', signal_id=s, source='single-transit/data/triage_A1.csv')
        else:
            t, col, th = CODEMAP[code]
            r.add(x.tic, t, 'fail', value=None if col is None else x[col], threshold=th, reason=x.fail[:160], signal_id=s)
    if kind == 'dip':
        r.add(193980106, 'verdict', 'pass', reason='Single-transit candidate: SES 39.7, 6796 ppm, 6.0 h, ~8.8 Re; passes every gate and follow-up check',
              source='single-transit/numbers.md, PROCESS_NOTES.md')
        for tic, d in ((66692069, '3.3% deep, 2.0 h'), (92026919, '5.0% deep, 2.0 h')):
            r.add(tic, 'verdict', 'info', reason=f'Passes the automatic gates but {d}, V-shaped: most likely an eclipsing binary; not followed up',
                  source='single-transit/PROCESS_NOTES.md')
    r.flush(); counts[rid] = r.written

# ======================================================================= EB search (RA 105, Dec -30)
r = fresh('backfill_eb-field-ra105', sample='eb-search-ra105-dec-30', date='2026-11-24',
          code_version='discovery-tess-ebs/repro scripts (search.py BLS)', threshold_version='eb-snr15-sde7',
          source='discovery-tess-ebs/repro/data/all_stars_search_results.csv')
e = pd.read_csv(EB + 'repro/data/all_stars_search_results.csv')
for _, x in e.iterrows():
    s = sig(x.P)
    r.add(x.tic, 'search.screened', 'info', value=x.ntr, reason='BLS 0.3-25 d, sectors 33-34')
    r.add(x.tic, 'search.bls_snr', 'pass' if x.snr > 15 else 'fail', value=x.snr, threshold='> 15', signal_id=s)
    r.add(x.tic, 'search.bls_sde', 'pass' if x.sde > 7 else 'fail', value=x.sde, threshold='> 7', signal_id=s,
          reason='BLS SDE missed at least one known long-period EB in this field (search not complete)')
EBV = {53820968: ('pass', 4.992027, 'New eclipsing binary; survived falsification and 2026-11-26 re-test'),
       64143368: ('pass', 6.620050, 'New eclipsing binary (e ~0.039); survived re-test; Gaia hints at a <1" companion, eclipses could be on either'),
       64143376: ('fail', 13.239668, 'Eclipses belong to neighbour TIC 64143368 (22" away), not this star'),
       65538814: ('fail', 1.880819, 'Already published: IJspeert et al. 2021/2024 EB catalogues'),
       96795845: ('fail', 2.866535, 'Already published: IJspeert et al. 2021/2024 EB catalogues')}
for tic, (o, Pd, why) in EBV.items():
    if o == 'fail' and 'IJspeert' in why:
        r.add(tic, 'novelty.literature', 'fail', reason=why, signal_id=sig(Pd))
    r.add(tic, 'verdict', o, reason=why, signal_id=sig(Pd), source='EB report + repro/README.md')
for _, x in pd.read_csv(EB + 'repro/data/vet.csv').iterrows():
    if x.tic not in EBV:
        r.add(x.tic, 'vet.eye', 'info', reason='shortlisted (SNR > 15, SDE > 7) and inspected; not one of the 4 reported finds (reason not in files)',
              signal_id=sig(x.P), source='repro/data/vet.csv')
for _, x in pd.read_csv(EB + 'repro/data/final_ids.csv').iterrows():
    known = x.gaia_vari == 'ECL' or str(x.vsx_nearest).endswith(' 0"')
    r.add(x.TIC, 'novelty.known_object', 'fail' if known else 'pass',
          reason=f'VSX nearest: {x.vsx_nearest}; Gaia vari: {x.gaia_vari}; NSS: {x.nss}; in EB catalogues: {x.in_EBcats}',
          source='repro/data/final_ids.csv')
r.flush(); counts['eb'] = r.written

# ======================================================================= third bodies (ETV)
r = fresh('backfill_etv-cvz', sample='etv-southern-cvz-ebs', date='2026-11-24',
          code_version='discovery-third-bodies etv.py + rank.py', threshold_version='etv-v1',
          source='discovery-third-bodies/etv_summary.csv, etv_ranked.csv')
rk = pd.read_csv(TB + 'etv_ranked.csv').set_index('tic')
for _, x in pd.read_csv(TB + 'etv_summary.csv').iterrows():
    sc = rk.score.get(x.tic) if x.tic in rk.index else None
    r.add(x.tic, 'etv.screened', 'info' if sc is not None else 'unmeasured', value=sc, signal_id=sig(x.P),
          reason='' if sc is not None else 'timed but not ranked (too few eclipse times)')
TRI = {300560295: (20, 'pass', 'RUWE 8.4 + acceleration solution', 'pass', 'Third-body candidate, strong: 18.6 min ETV, P2 ~6.1 yr; eclipses deepening 2%->4%'),
       167208380: (21, 'pass', 'RUWE 3.2 + acceleration', 'pass', 'EBLM J0629-67: third-body candidate, strongest and most unusual (127 min ETV, compact triple, depth +30-50%)'),
       55369219: (47, 'pass', 'RUWE 4.3 + acceleration; Gaia SB2 P=3.95897 d', 'pass', 'HD 34001: third-body candidate, strong (4.9 min LTTE, P2 623 d); best Gaia DR4 test'),
       167304040: (21, 'fail', 'RUWE 1.12, no acceleration', 'fail', 'Third-body lead, weakest: 29.5 min drift is real but orbit not measurable yet; no Gaia support')}
for tic, (ratio, go, gwhy, inj, why) in TRI.items():
    r.add(tic, 'etv.amplitude_vs_null', 'pass', value=ratio, threshold='> 5x own-noise max', date='2026-11-26', source='discovery-tess-ebs/retest/REPORT.md')
    r.add(tic, 'etv.injection_recovery', inj, date='2026-11-26', source='discovery-tess-ebs/retest/REPORT.md',
          reason='injected wobbles recovered' if inj == 'pass' else 'wobble found but its period and size not recovered (baseline too short)')
    r.add(tic, 'gaia.companion', go, reason=gwhy, date='2026-11-26', source='discovery-tess-ebs/retest/data/gaia_targets.csv')
    r.add(tic, 'pixel.host', 'pass', reason='eclipse light comes from within ~1" of the target', date='2026-11-26', source='retest/data/pixel_*_summary.json')
    r.add(tic, 'novelty.literature', 'pass', reason='no prior third-star claim (ADS/SIMBAD/VSX 2026-11-26)', date='2026-11-26', source='retest/REPORT.md')
    r.add(tic, 'verdict', 'pass', reason=why, date='2026-11-26', source='discovery-tess-ebs/retest/REPORT.md')
for tic, ref in [(38699825, 'Marcadon+2026'), (141685465, 'Marcadon+2026'), (150361911, 'Marcadon+2026'), (260161144, 'Marcadon+2026'),
                 (373915220, 'Marcadon+2026'), (350480660, 'Triaud+2017 RV triple (EBLM J0543-57); our ETV matches')]:
    r.add(tic, 'novelty.literature', 'fail', reason=f'third body already published: {ref}')
    r.add(tic, 'verdict', 'fail', reason=f'Not new: {ref}')
try:
    import lccache as lc
    toi = lc.toi_table()
    for n in (275, 827):
        m = toi[toi.TOI.astype(float).astype(int) == n]
        if len(m):
            t = int(m['TIC ID'].iloc[0])
            r.add(t, 'novelty.literature', 'fail', reason=f'TOI-{n}: third body already published (Czavalinga+2023)')
            r.add(t, 'verdict', 'fail', reason=f'Not new: TOI-{n} (Czavalinga+2023)')
except Exception as ex:
    print('TOI lookup skipped:', ex)
r.add(260502102, 'verdict', 'info', reason='Re-interpretation: we see dominant light-travel-time ETV + depth growth, where Esmer+2025 said apsidal motion')
for tic in (53820968, 64143368):
    r.add(tic, 'etv.screened', 'info', reason='FFI eclipse timing flat to ~0.5 min 2021-26: no third body seen', date='2026-11-24')
r.flush(); counts['etv'] = r.written

# ======================================================================= stellar re-test of the 2 EBs
r = fresh('backfill_stellar-retest-ebs', sample='eb-search-ra105-dec-30', date='2026-11-26',
          code_version='discovery-tess-ebs/retest scripts', threshold_version='retest-v1', source='discovery-tess-ebs/retest/REPORT.md')
r.add(53820968, 'pixel.host', 'pass', value=0.8, reason='missing light 0.8+-0.1" from target, 8 sectors; 6 brighter-enough neighbours rejected', signal_id=sig(4.992027))
r.add(64143368, 'pixel.host', 'pass', value=4.3, reason='joint fit: all signal on target, neighbour 64143376 zero; free centroid 4.3" S (bright star 35")', signal_id=sig(6.620050))
r.add(53820968, 'stellar.luminosity_match', 'pass', value=0.85, reason='L from eclipse fit / L Gaia', signal_id=sig(4.992027))
r.add(64143368, 'stellar.luminosity_match', 'pass', value=0.98, reason='L from eclipse fit / L Gaia', signal_id=sig(6.620050))
r.add(53820968, 'novelty.spoc_tce', 'info', reason='SPOC TCE on neighbour TIC 53820984 whose centroid offset (61.7") points at this star; never a TOI', signal_id=sig(4.992027))
r.add(64143368, 'gaia.companion', 'info', value=34, reason='Gaia ipd_frac_multi_peak 34%: possible <1" companion', signal_id=sig(6.620050))
r.flush(); counts['retest'] = r.written

# ======================================================================= supersessions
for f in os.listdir(vd.SUPERSEDE):
    if f.startswith('backfill_'):
        os.remove(os.path.join(vd.SUPERSEDE, f))
SUP = [
    dict(run_id='backfill_planets-run1', test='search.sde',
         note='SDE > 9 later found too loose: run-1 null max ~17, 0.1% survey false-alarm level ~26 (paper round 3). Use ~26 or a fresh null.'),
    dict(run_id='backfill_planets-run1', test='vet.odd_even',
         note='white-noise error bars overstate odd/even significance on active stars (run 3); use transit-to-transit scatter.'),
    dict(run_id='backfill_planets-run2', test='search.shortlist',
         note='run-2 search was blind to P > ~28 d for short-season stars (srch3.sde bug) and kept only 5 peaks; recovered 12/24 known TOIs. Not shortlisted does NOT mean no planet.'),
    dict(run_id='backfill_planets-run2', test='vet.odd_even',
         note='white-noise error bars overstate odd/even significance on active stars (run 3); use transit-to-transit scatter.'),
]
for i, s in enumerate(SUP):
    row = pd.DataFrame([dict(run_id=s['run_id'], sample='', test=s['test'], threshold_version='', note=s['note'],
                             date='2026-11-26', by='backfill')])
    vd._atomic_write(os.path.join(vd.SUPERSEDE, f'backfill_{i:02d}.csv'), row.to_csv(index=False).encode(), overwrite=True)

vd._invalidate()
t = vd.table(refresh=True)
print(len(t), 'rows,', t.star_id.nunique(), 'stars')
print(vd.summary().to_string())
