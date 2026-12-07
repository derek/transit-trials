"""Every number in the README, recomputed from the run files: cutoffs from the upside-down run, real events above them,
fake-transit recovery, and how many real crossings TESS should have caught if every Gaia orbit were a real Jupiter-size
companion (expected count = sum over stars and the two conjunctions of: chance the orbit lines up x chance a crossing fell
on a half-day with good TESS data x recovery of fakes on that kind of star).
   python s07_analyse.py OUT_DIR   (run in the work folder; writes OUT_DIR/numbers.json and OUT_DIR/data/*.csv)"""
import sys, os, json, glob, collections
import numpy as np, pandas as pd
from transit import sgates
sys.path.insert(0, '/home/user/transit-trials/ops/gaia-dr4/scripts')
import wobble_gates as W
OUT = sys.argv[1]; os.makedirs(os.path.join(OUT, 'data'), exist_ok=True)
CAL = sgates.load(5); SG = sgates._ses_gate(CAL); cls = lambda d: sgates.duration_class(SG, d)


def wilson(k, n, z=1.96):
    if n == 0: return [0.0, 1.0]
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0, c - h), 3), round(min(1, c + h), 3)]


S = pd.read_parquet('sample_tic.parquet'); ids = set(S.tic.astype(int))
R = {}
for f in sorted(glob.glob('run/search_*.jsonl')):
    for l in open(f):
        r = json.loads(l)
        if r['tic'] in ids and ('dip' in r or r['tic'] not in R): R[r['tic']] = r
searched = {t: r for t, r in R.items() if 'dip' in r}; unmeasured = {t: r for t, r in R.items() if 'dip' not in r}
G = [json.loads(l) for l in open('run/gated.jsonl')]
gerr = [g for g in G if 'error' in g]; G = [g for g in G if 'error' not in g and g['tic'] in ids]
E = pd.DataFrame([dict(tic=g['tic'], kind='real' if g['sign'] == 1 else 'null', t=g['event'][0], dur_h=g['event'][1], depth=g['event'][2], ses=g['event'][3],
                       sector=g['event'][4], rp_re=g['rp_re'], first_fail=g['first_fail'] or '', first_fail_outcome=g['first_fail_outcome'] or '',
                       pass_all_but_ses=g['pass_all_but_ses'], source=searched[g['tic']]['source']) for g in G])
ok = E[E.pass_all_but_ses]
null_ses = {c: [float(x) for x in ok[(ok.kind == 'null') & (ok.dur_h.map(cls) == c)].ses] for _, c in SG['classes']}
cut = sgates.ses_cutoffs(CAL, len(searched), null_ses)
E['cut'] = E.dur_h.map(cls).map(cut); E['above_cut'] = E.pass_all_but_ses & (E.ses > E.cut)
E.to_csv(os.path.join(OUT, 'data', 'events.csv'), index=False)
above = E[E.above_cut]
# fakes
J = [json.loads(l) for l in open('run/inject.jsonl')]; J = [j for j in J if 'error' not in j and j['tic'] in ids]
for j in J: j['rec'] = bool(j.get('pass_gates') and j['ses'] > cut[cls(j['dur_found'])])
JD = pd.DataFrame([dict(tic=j['tic'], source=j['source'], Tmag=j['Tmag'], depth=j['depth'], dur_h=j['dur_h'], found=j['found'], pass_gates=bool(j.get('pass_gates')), rec=j['rec'],
                        first_fail=(j.get('fails') or [''])[0] if j['found'] else 'not found') for j in J])
JD.to_csv(os.path.join(OUT, 'data', 'fakes.csv'), index=False)
bins = [(0, 10), (10, 11.5), (11.5, 12.5), (12.5, 13.5), (13.5, 99)]
rec_by = {f'T{lo}-{hi}': dict(n=int(m.sum()), recovered=int(JD.rec[m].sum()), share_95=wilson(int(JD.rec[m].sum()), int(m.sum())))
          for lo, hi in bins for m in [(JD.Tmag >= lo) & (JD.Tmag < hi)]}
rec_star = dict(zip(JD.tic, JD.rec))
# expected number of crossings caught
RJ = 0.10045; AU = 215.032; n = 2000; J2010 = 2455197.5 - 2457000.0
exp_geo = exp_cov = exp_rec = 0.0; per_star = []
for r in S.itertuples():
    rs = np.random.default_rng(int(r.source_id) % 2 ** 32 + 7)
    fx = lambda v, e: rs.normal(v, e if np.isfinite(e) and e < 1e6 else 0, n)
    P = fx(r.period_o, r.period_error); e = np.clip(fx(r.eccentricity, r.eccentricity_error), 0, 0.95); tp = fx(r.t_periastron, r.t_periastron_error)
    if np.isfinite(r.a_thiele_innes):
        _, inc, w, _ = W.campbell(*[fx(getattr(r, k + '_thiele_innes'), getattr(r, k + '_thiele_innes_error')) for k in 'abfg'])
    else:
        inc = np.radians(fx(r.inclination, r.inclination_error)); w = np.radians(fx(r.arg_periastron, r.arg_periastron_error))
    Rs = r.rad if np.isfinite(r.rad) and r.rad > 0 else r.R_ms
    arel = ((rs.normal(r.m1, 0.1 * r.m1, n) + r.m2_mj / W.MJ_PER_MSUN) * (P / 365.25) ** 2) ** (1 / 3) * AU
    hd = np.array(searched[int(r.tic)]['halfdays']) if int(r.tic) in searched else np.array([], int)
    g = c = 0.0
    for nu in (np.pi / 2 - w, 3 * np.pi / 2 - w):
        rr = arel * (1 - e ** 2) / (1 + e * np.cos(nu)); tr = np.abs(rr * np.cos(inc) / Rs) < 1 + RJ / Rs
        g += tr.mean()
        if len(hd) and tr.any():
            Eanom = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
            t0 = (tp + (Eanom - e * np.sin(Eanom)) / (2 * np.pi) * P + J2010)[tr]; Pt = P[tr]
            # NOTE Gaia's t_periastron zero point is taken as J2010.0 here, as in ops/gaia-dr4/scripts/wobble_transits.py; the count below only needs
            # the crossing phase to be random with respect to TESS's observing windows, which holds for any zero point.
            hit = np.zeros(len(t0), bool)
            for k in range(int((hd.min() / 2 - 1325) // max(Pt.min(), 1)) - 2, int((hd.max() / 2 - 1325) // max(Pt.min(), 1)) + 60):
                tt = t0 + np.ceil((1325 - t0) / Pt) * Pt + k * Pt
                hit |= np.isin(np.floor(tt * 2).astype(int), hd)
            c += tr.mean() * hit.mean()
    exp_geo += g; exp_cov += c; exp_rec += c * (1.0 if rec_star.get(int(r.tic)) else 0.0)
    per_star.append(dict(source_id=int(r.source_id), tic=int(r.tic), lines_up=g, lines_up_and_observed=c, fake_recovered=bool(rec_star.get(int(r.tic), False))))
pd.DataFrame(per_star).to_csv(os.path.join(OUT, 'data', 'expected_per_star.csv'), index=False)
kn = E[(E.first_fail == 'K0')]
N = dict(stars_in_sample=len(S), by_search=dict(S.search.value_counts()), stars_searched=len(searched), by_source=dict(collections.Counter(r['source'] for r in searched.values())),
         stars_unmeasured=len(unmeasured), unmeasured_reason=dict(collections.Counter((r.get('unmeasured') or r.get('error'))[:60] for r in unmeasured.values())),
         gate_errors=len(gerr), events_ses_gt7=dict(E.kind.value_counts()), pass_all_gates_but_ses=dict(ok.kind.value_counts()),
         null_max_after_gates={c: (max(v) if v else None) for c, v in null_ses.items()}, cutoffs_used=cut, first_fail_counts={k: dict(collections.Counter(E[(E.kind == k) & ~E.pass_all_but_ses].first_fail)) for k in ('real', 'null')},
         real_above_cutoff=above[above.kind == 'real'][['tic', 't', 'dur_h', 'depth', 'ses', 'sector', 'rp_re', 'source']].to_dict('records'),
         real_passing_gates_below_cut=ok[(ok.kind == 'real') & ~ok.tic.isin(above.tic)].sort_values('ses', ascending=False)[['tic', 't', 'dur_h', 'depth', 'ses', 'rp_re']].head(5).to_dict('records'),
         known_host_stars_with_events=sorted(int(x) for x in kn[kn.kind == 'real'].tic.unique()),
         fakes=dict(n=len(JD), found=int(JD.found.sum()), pass_gates=int(JD.pass_gates.sum()), recovered=int(JD.rec.sum()), recovered_95=wilson(int(JD.rec.sum()), len(JD)),
                    by_brightness=rec_by, first_fail=dict(collections.Counter(JD[~JD.rec].first_fail).most_common(6)), median_depth=float(JD.depth.median()), median_dur_h=float(JD.dur_h.median())),
         expected=dict(orbits_lining_up_all_2007=round(exp_geo, 1), lining_up_and_on_a_half_day_with_tess_data=round(exp_cov, 2), and_recoverable=round(exp_rec, 2)))
json.dump(N, open(os.path.join(OUT, 'numbers.json'), 'w'), indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x))
print(json.dumps(N, indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x)))
