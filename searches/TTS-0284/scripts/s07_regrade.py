"""Item 1 + 2 into the catalogue. Pre-declared rules:
 - a 'possible' companion that the radial velocities 'see' (p <= 0.01) becomes solid; nothing else changes the star count (a solid companion that is 'not seen' stays solid and is flagged: an astrometric orbit can have a small RV signal).
 - grade: a group that failed 3D before and is still 'not bound' stays doubtful; a group graded Holds whose radial-velocity 3D verdict is 'not bound' becomes Doubtful; a group whose old grade was Doubtful only because of bound_3d and whose new verdict is 'unsettled' becomes Not settled; a Holds group with an 'unsettled' verdict stays Holds but is marked 3D unsettled; nothing is ever upgraded to Holds."""
import json, csv, collections
cat = json.load(open('searches/TTS-0284/data/swarm_catalog.json')); rv = json.load(open('searches/TTS-0284/data/rv_fits.json')); los = json.load(open('searches/TTS-0284/data/los_recheck.json'))
rows = []
for g in cat:
    i = g['id']; L = los[i]; up = 0; seen = {}; flags = []
    for k in 'ab':
        x = rv[g['star_' + k]]; comps = x.get('companions', []); seen[k] = '/'.join(f"{c['period']:g}:{c['verdict']}" for c in comps) or ('no RV' if x['status'] == 'unmeasured' else '-')
        for gc, c in zip(g[k]['companions'], comps):
            if gc['status'] == 'POSSIBLE' and c['verdict'] == 'seen': up += 1
            if gc['status'] == 'SOLID' and c['verdict'] == 'not seen': flags.append(f"{k.upper()} {gc['period']:g} d not seen in RV")
    old = g['grade']; v = L['verdict']
    if old.startswith('Holds') and v == 'not bound': new = 'Doubtful: bound_3d (radial velocities)'
    elif old.startswith('Doubtful') and old.endswith('bound_3d') and v == 'unsettled': new = 'Not settled (3D now unsettled)'
    elif old.startswith('Holds') and v == 'unsettled': new = 'Holds in the cheap tests (3D unsettled)'
    else: new = old
    rows.append(dict(id=i, gaia_dr4_star_a=g['star_a'], gaia_dr4_star_b=g['star_b'], stars_solid_before=g['stars_solid'], stars_solid_after=g['stars_solid'] + up, stars_possible=g['stars_possible'],
                     rv_star_a=seen['a'], rv_star_b=seen['b'], rv_flags='; '.join(flags), los_verdict=v, dv3_low=L.get('dv3_low'), dv3_high=L.get('dv3_high'), v_esc=L.get('v_esc'), old_grade=old, new_grade=new))
with open('searches/TTS-0284/data/swarm_catalog_v2.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(collections.Counter(r['new_grade'] for r in rows)); print(collections.Counter(r['old_grade'].split(':')[0] for r in rows))
for r in rows:
    if r['old_grade'] != r['new_grade'] or r['stars_solid_after'] != r['stars_solid_before']: print(r['id'], r['stars_solid_before'], '->', r['stars_solid_after'], r['old_grade'], '->', r['new_grade'], r['los_verdict'])
