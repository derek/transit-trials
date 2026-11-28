"""Write the DR3 rehearsal verdict rows (ledger Gaia focus A6b): one row per star and gate bh.GB0-GB6 plus
'verdict', for the 7 known answers (as rehearse.py) and the 32 addendum impostors (as rehearse_addendum.py).
Gate values are recomputed here with the same inputs those scripts use. sample='gaia-dr3-bh-rehearsal',
threshold_version='prereg_bh_v1', data_kind='control' (known answers, not a search). Run once: python3 -I write_verdicts.py"""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/scripts'); import bh_gates as B
os.environ.setdefault('TT_MODEL', 'claude-opus-5-5')
d = pd.read_csv('dr3_orbits_fM_gt_0.3_scored.csv'); ap = pd.read_csv('dr3_flame_knowns.csv')
TH = {'GB0': '>= 10 and Halbwachs cuts', 'GB1': '> 3 Msun', 'GB2': 'e <= 0.90, not 1 yr', 'GB3': '>= 2',
      'GB4': '>= 0.5 / 0.3', 'GB5': 'all four hold', 'GB6': 'no neighbour; ipd <= 10'}
known = pd.read_csv('known_answers_dr3.csv', dtype={'source_id': str})
add = pd.read_csv('known_answers_addendum_dr3.csv', dtype={'source_id': str})
stars = [(r.source_id, 'v1 known answer: ' + r['name'], True) for _, r in known.iterrows()] + \
        [(r.source_id, 'addendum impostor: ' + r.group, False) for _, r in add.iterrows()]
run = vd.Run(sample='gaia-dr3-bh-rehearsal', threshold_version='prereg_bh_v1', data_kind='control',
             code_version='bh_gates.py + dr3_rehearsal/write_verdicts.py; model ' + os.environ['TT_MODEL'])
n = 0
for sid, why, full in stars:
    star = f'Gaia DR3 {sid}'; m = d[d.source_id == int(sid)]
    if not len(m):
        run.add(star, 'verdict', 'info', reason=why + '; no DR3 orbit with fM > 0.3', gaia_dr3=sid); n += 1; continue
    r = m.iloc[0].to_dict(); s = dict(r); s['a0_error'] = r['a0_err']; s['refit'] = None
    if full:   # the v1 known answers had FLAME, K and neighbour look-ups (rehearse.py)
        A, Bt, F, G = r['a_thiele_innes'], r['b_thiele_innes'], r['f_thiele_innes'], r['g_thiele_innes']
        u = (A*A+Bt*Bt+F*F+G*G)/2; v = A*G-Bt*F; a0 = np.sqrt(u+np.sqrt(u*u-v*v)); inc = np.arccos(np.clip(v/a0**2, -1, 1))
        s['K_pred'] = 2*np.pi*(a0/r['parallax'])*abs(np.sin(inc))/((r['period']/365.25)*np.sqrt(1-r['eccentricity']**2))*4.74
        a = ap[ap.source_id == int(sid)]
        if len(a) and np.isfinite(a.lum_flame.iloc[0]):
            giant = (a.evolstage_flame.iloc[0] > 420) if np.isfinite(a.evolstage_flame.iloc[0]) else False
            s['lum_star'] = a.lum_flame.iloc[0]; s['m1_lo'] = 0.6 if giant else a.mass_flame_lower.iloc[0]
        s['nb_bright_within_2as'] = False
    res = B.gates(s); t = B.tier(res)
    for g, st, val in res:
        k = g.split()[0]
        run.add(star, 'bh.' + k, st, value=None if val is None else float(val), threshold=TH[k], gaia_dr3=sid,
                reason='DR3 rehearsal, ' + why + ('; DR3 has no epoch astrometry' if k == 'GB5' else '')); n += 1
    run.add(star, 'verdict', 'fail' if t == 'Ruled out' else 'pass', reason=f'DR3 rehearsal tier {t}; {why}', gaia_dr3=sid); n += 1
run.flush(); print('rows', n, 'stars', len(stars), 'run', getattr(run, 'run_id', '?'))
