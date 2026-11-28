"""DR3 rehearsal of the impostor lists added in prereg_bh_v1_addendum.yaml (2026-11-28, before DR4).
Same gates (scripts/bh_gates.py, V1), same DR3 table (dr3_orbits_fM_gt_0.3_scored.csv) as rehearse.py.
No FLAME / neighbour look-ups for these (GB3, GB6 unmeasured): every one must still come out Ruled out
or absent (no DR3 orbit with fM > 0.3), i.e. never reach the black hole list.
Run: python3 -I rehearse_addendum.py known_answers_addendum_dr3.csv"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/scripts'); import bh_gates as B
d = pd.read_csv('dr3_orbits_fM_gt_0.3_scored.csv')
EB23 = {3664684869697065984: 'El-Badry+2023 app. E: spurious, ruled out by APOGEE RVs'}
NS21 = [2995961897685517312, 6481502062263141504, 5820382041374661888, 1871419337958702720, 5530442371304582912,
        5136025521527939072, 4922744974687373440, 1434445448240677376, 3494029910469026432, 1694708646628402048,
        4637171465304969216, 5580526947012630912, 1350295047363872512, 2426116249713980416, 6328149636482597888,
        1058875159778407808, 1801110822095134848, 2397135910639986304, 1028887114002082432, 465093354131112960,
        1007185297091149824]
SPUR = [4482912934572480384, 3263804373319076480, 2912474227443068544, 6001459821083925120, 3869650535947137920,
        6593763230249162112, 6092954989675820416, 1749013354127453696, 6588211521163024640, 747174436620510976]
role = dict(EB23)
role.update({s: 'El-Badry+2024b neutron-star candidate (1.26-1.90 Msun), not a black hole' for s in NS21})
role.update({s: 'El-Badry+2024b app. A: astrometric orbit ruled out by RV follow-up' for s in SPUR})
rows = []
for sid, why in role.items():
    m = d[d.source_id == sid]
    if not len(m):
        rows.append(dict(source_id=sid, group=why, tier_dr3='absent (no DR3 orbit with fM > 0.3)', fM=np.nan, fM_lo2s=np.nan,
                         outcome_ok=True)); continue
    r = m.iloc[0].to_dict(); s = dict(r); s['a0_error'] = r['a0_err']; s['refit'] = None
    res = B.gates(s); t = B.tier(res)
    row = dict(source_id=sid, group=why, tier_dr3=t, fM=round(r['fM'], 3), fM_lo2s=round(r['fM_lo2s'], 3))
    for g, st, val in res: row[g.split()[0]] = st
    row['in_gap_list_1_3'] = bool(1.0 <= r['fM_lo2s'] <= 3.0)
    row['outcome_ok'] = (t == 'Ruled out')
    rows.append(row)
o = pd.DataFrame(rows); pd.set_option('display.width', 250)
print(o.drop(columns='group').to_string(index=False))
print('all right:', bool(o.outcome_ok.all()), ' n =', len(o), ' in 1-3 Msun gap list:', int(o.get('in_gap_list_1_3', pd.Series(dtype=bool)).fillna(False).sum()))
o.to_csv(sys.argv[1], index=False)
