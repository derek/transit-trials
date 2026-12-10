"""TTS-0283 s02: a second, stricter blending cut for the line-of-sight half of the 3D speed test, on all 50 Swarm groups.
Idea and flag choices from Seth Ruble's check of SWM-009 (github.com/rubleseth/gaia-dr4-quintuple-verification, v2). The TTS-0259 method is kept and reported beside it.
Rules written before the results were read:
 - a visit is 'clean' if radial_velocity_status has bit 55 (reblended) and bit 56 (deblended) clear, none of the ambiguity bits 2, 5, 8, 11, 20 set,
   and the neighbour sits more than 1.8 arcsec from the star ACROSS the scan: |sep * sin(scan angle - position angle to the neighbour)| > 1.8.
   Scan angle: the star's own epoch astrometry by transit_id, else the neighbour's visit within 0.005 d (same scan), else that visit is not clean ('no scan angle').
 - systemic speed of each star from its clean visits only: constant + a sinusoid at each companion period TTS-0259 called 'seen' (same fit as TTS-0259 s03).
   Needs at least (number of fitted terms + 3) clean visits and at least 6; otherwise 'unmeasured'.
 - 3D gap = sqrt(sideways^2 + line-of-sight^2), line-of-sight taken at -1 sigma (low) and +1 sigma (high). No blending allowance: the visits are the clean ones.
   'bound' if high < escape speed; 'not bound' if low > escape speed; else 'unsettled'.
 - motion-correction flag (bit 54): share of valid visits with it set, per star. A pair is flagged 'asymmetric' if the two shares differ by more than 0.5."""
import json, csv, os, math, collections, numpy as np
D = 'searches/TTS-0284/control'
cat = json.load(open('searches/TTS-0284/control/data/swarm_catalog.json')); fits = json.load(open('searches/TTS-0284/control/data/rv_fits.json'))
old = json.load(open('searches/TTS-0284/control/data/los_recheck.json')); pos = json.load(open(D + '/data/positions.json'))
AMBIG = (2, 5, 8, 11, 20)
def scan(sid):
    p = f'{D}/data/scan/{sid}.csv'
    return [(r['transit_id'], float(r['time_d']), float(r['scan_pos_angle_deg'])) for r in csv.DictReader(open(p))] if os.path.exists(p) else []
def visits(sid):
    p = f'searches/TTS-0284/control/data/rv/{sid}.csv'
    if not os.path.exists(p): return []
    return [r for r in csv.DictReader(open(p)) if r['rv_validity_flag'] == 'True' and r['outlier_status'] == '0' and r['radial_velocity'] not in ('None', 'nan')]
def gamma(sid, rows):
    comps = [c for c in fits.get(sid, {}).get('companions', []) if c['verdict'] == 'seen']
    npar = 1 + 2 * len(comps)
    if len(rows) < max(6, npar + 3): return None
    t = np.array([float(r['obs_time_rv']) for r in rows]); v = np.array([float(r['radial_velocity']) for r in rows]); e = np.array([float(r['radial_velocity_error']) for r in rows]); w = 1 / e ** 2
    cols = [np.ones_like(t)]
    for c in comps:
        fq = 1 / c['best_period']; cols += [np.sin(2 * np.pi * fq * t), np.cos(2 * np.pi * fq * t)]
    X = np.column_stack(cols)
    try: cov = np.linalg.inv(X.T @ (w[:, None] * X))
    except np.linalg.LinAlgError: return None
    beta = cov @ (X.T @ (w * v)); res = v - X @ beta
    if not np.isfinite(cov[0, 0]) or cov[0, 0] <= 0: return None
    return float(beta[0]), max(math.sqrt(cov[0, 0]), math.sqrt((w * res ** 2).sum() / w.sum() / len(t))), len(t)
META = json.load(open(D + '/data/meta.json'))
out = {}
for g in cat:
    a, b = str(g['star_a']), str(g['star_b']); n = g['pair_numbers']; rec = dict(old_verdict=old[g['id']]['verdict'])
    if a not in pos or b not in pos: rec.update(verdict='unmeasured', why='no position'); out[g['id']] = rec; continue
    (ra1, de1), (ra2, de2) = pos[a], pos[b]
    mt = META[int(g['id'][4:]) - 1]
    if mt['m'] == a: ra1 += mt['dra']; de1 += mt['ddec']
    else: ra2 += mt['dra']; de2 += mt['ddec']
    dx = (ra2 - ra1) * math.cos(math.radians((de1 + de2) / 2)) * 3600; dy = (de2 - de1) * 3600
    sep = math.hypot(dx, dy); pa = math.degrees(math.atan2(dx, dy))        # position angle A -> B, east of north
    sc = {a: scan(a), b: scan(b)}; stars = {}
    for s, other in ((a, b), (b, a)):
        V = visits(s); own = {x[0]: x[2] for x in sc[s]}; oth = sc[other]; clean = []; cnt = collections.Counter(); b54 = 0
        for r in V:
            st = int(r['radial_velocity_status']); b54 += (st >> 54) & 1
            flags_ok = not ((st >> 55) & 1 or (st >> 56) & 1 or any((st >> k) & 1 for k in AMBIG))
            ang = own.get(r['transit_id'])
            if ang is None and oth:
                t = float(r['obs_time_rv']); j = min(oth, key=lambda x: abs(x[1] - t))
                if abs(j[1] - t) < 0.005: ang = j[2]
            if not flags_ok: cnt['flagged'] += 1
            elif ang is None: cnt['no scan angle'] += 1
            elif abs(sep * math.sin(math.radians(ang - pa))) <= 1.8: cnt['neighbour in the scan line'] += 1
            else: cnt['clean'] += 1; clean.append(r)
        stars[s] = dict(valid=len(V), clean=len(clean), dropped=dict(cnt), bit54_share=round(b54 / len(V), 2) if V else None, g=gamma(s, clean))
    sa, sb = stars[a], stars[b]
    rec.update(sep_arcsec=round(sep, 2), valid=[sa['valid'], sb['valid']], clean=[sa['clean'], sb['clean']], dropped=[sa['dropped'], sb['dropped']], bit54_share=[sa['bit54_share'], sb['bit54_share']])
    rec['bit54'] = 'unmeasured' if None in rec['bit54_share'] else ('asymmetric' if abs(sa['bit54_share'] - sb['bit54_share']) > 0.5 else 'same')
    if not n.get('dv_tan') or not n.get('v_esc'): rec.update(verdict='unmeasured', why='no sideways numbers')
    elif sa['g'] is None or sb['g'] is None: rec.update(verdict='unmeasured', why='too few clean visits on a star')
    else:
        d = abs(sa['g'][0] - sb['g'][0]); sig = math.hypot(sa['g'][1], sb['g'][1]); lo = math.hypot(n['dv_tan'], max(0, d - sig)); hi = math.hypot(n['dv_tan'], d + sig)
        rec.update(dv_los=round(d, 2), dv_los_err=round(sig, 2), dv3_low=round(lo, 2), dv3_high=round(hi, 2), v_esc=n['v_esc'], old_dv_los=old[g['id']].get('dv_los'),
                   verdict='bound' if hi < n['v_esc'] else ('not bound' if lo > n['v_esc'] else 'unsettled'))
    out[g['id']] = rec
json.dump(out, open(D + '/data/strict_recheck.json', 'w'), indent=1)
C = collections.Counter
print('strict', C(v['verdict'] for v in out.values())); print('why', C(v.get('why') for v in out.values() if v['verdict'] == 'unmeasured'))
print('old x strict', sorted(C((v['old_verdict'], v['verdict']) for v in out.values()).items()))
print('bit54', C(v.get('bit54') for v in out.values()))
for k, v in out.items():
    if v['verdict'] != 'unmeasured' or v.get('bit54') == 'asymmetric': print(k, v.get('sep_arcsec'), v['old_verdict'], '->', v['verdict'], v.get('old_dv_los'), v.get('dv_los'), v.get('dv_los_err'), v.get('dv3_low'), v.get('dv3_high'), v.get('v_esc'), v.get('clean'), v.get('valid'), v.get('bit54_share'))
