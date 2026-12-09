"""TTS-0284 step 11: one table for the 179 further pairs. Grade = TTS-0259's regrade (s07_regrade.py), then TTS-0283's rule: a group graded Holds or Not settled
whose all-visits or clean-visit speed test says 'not bound' becomes Doubtful. Rules fixed before the results were read (they are the two earlier searches' rules).
'Bound in both' = both speed tests say bound (the upper end of the 3D gap is below escape speed)."""
import json, csv, collections
N = 'searches/TTS-0284/data/'
cat = json.load(open(N + 'swarm_catalog.json')); los = json.load(open(N + 'los_recheck.json')); st = json.load(open(N + 'strict_recheck.json'))
pa = {r['id']: r for r in json.load(open(N + 'prior_art.json'))['results']}; v2 = {r['id']: r for r in csv.DictReader(open(N + 'swarm_catalog_v2.csv'))}
rows = []
for g in cat:
    i = g['id']; n = g['pair_numbers']; a, b = los[i]['verdict'], st[i]['verdict']; grade = v2[i]['new_grade']
    if (a == 'not bound' or b == 'not bound') and (grade.startswith('Holds') or grade.startswith('Not settled')): grade = 'Doubtful: speed test (not bound)'
    lists = [k for k, v in pa[i]['lists'].items() if v == 'listed']
    rows.append(dict(id=i, gaia_dr4_star_a=g['star_a'], gaia_dr4_star_b=g['star_b'], stars_solid=g['stars_solid'], stars_possible=g['stars_possible'], refit_measured_of_2=g['refit_measured'],
                     sep_arcsec=n.get('sep_arcsec'), dist_pc=n.get('dist_pc'), cheap_grade=g['grade'], speed_all_visits=a, speed_clean_visits=b, motion_flag=st[i].get('bit54'),
                     on_lists=' '.join(lists) or 'none of the four', final_grade=grade))
with open(N + 'swarm_catalog_v4.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
C = collections.Counter
print(len(rows), C(r['final_grade'].split(':')[0].split(' (')[0] for r in rows))
print('speed (all, clean):', sorted(C((r['speed_all_visits'], r['speed_clean_visits']) for r in rows).items()))
print('on none of four:', sum(r['on_lists'] == 'none of the four' for r in rows), '; on none & 4+ solid & not Doubtful:', [r['id'] for r in rows if r['on_lists'] == 'none of the four' and r['stars_solid'] >= 4 and not r['final_grade'].startswith('Doubtful')])
bb = [r for r in rows if r['speed_all_visits'] == 'bound' and r['speed_clean_visits'] == 'bound']
print('bound in both:', [(r['id'], r['stars_solid'], r['sep_arcsec'], r['final_grade'], r['on_lists'], r['motion_flag']) for r in bb])
print('bound in at least one:', sum('bound' in (r['speed_all_visits'], r['speed_clean_visits']) for r in rows))
print('solid>=4:', sum(r['stars_solid'] >= 4 for r in rows), ' solid>=5:', [r['id'] for r in rows if r['stars_solid'] >= 5])
print('beyond 30 arcsec:', sum(float(r['sep_arcsec'] or 0) > 30 for r in rows), 'bound-in-one among them:', [r['id'] for r in rows if float(r['sep_arcsec'] or 0) > 30 and 'bound' in (r['speed_all_visits'], r['speed_clean_visits'])])
