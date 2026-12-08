"""Step 3: cheap tests on the 14 pairs. Rules were written before the per-pair results were read.
A missing value is 'unmeasured', never a pass. Output: data/fourteen_tests.json and .csv"""
import json, math, csv, sys, collections
sys.path.insert(0, 'scripts')
from common import f, KMS, BASELINE_D

D = json.load(open('data/fourteen_rows.json'))
by = lambda key: collections.defaultdict(list, {k: v for k, v in _group(D[key]).items()})
def _group(rows):
    g = collections.defaultdict(list)
    for r in rows or []:
        g[r['source_id']].append(r)
    return g
SRC = {r['source_id']: r for r in D['gaia_source']}
TB, MU, MA, RV, DR3 = by('two_body'), by('multiple'), by('masses'), by('rvs'), by('dr3_two_body')
SAME = 0.10       # two periods within 10% are the same orbit (3% at first: it counted one long orbit twice, 1019 and 1051 d)
MIN_SEP = 2.5     # arcsec; closer than this the neighbour's light can fake a wobble
SIG2 = 5.0        # second-orbit size over its error


def same(p, q):
    return p and q and abs(p - q) / max(p, q) <= SAME


def orbits(sid):
    """Distinct orbits claimed for one star -> list of dict(period, kinds, settled, support)."""
    found = []
    def add(period, kind, ok_fit, note=''):
        if not period:
            return
        for o in found:
            if same(o['period'], period):
                o['kinds'].add(kind); o['ok_fit'] = o['ok_fit'] or ok_fit; return
        found.append(dict(period=period, kinds={kind}, ok_fit=ok_fit, note=note))
    for r in MU[sid]:
        if r['solution_type'] == 'OrbitalAlternativeMultiple':
            add(f(r['period']), 'astrometry', True)
            a2, e2 = f(r['semi_major_axis2']), f(r['semi_major_axis2_error'])
            add(f(r['period2']), 'astrometry', bool(a2 and e2 and a2 / e2 >= SIG2))
        else:   # orbit plus trend / jerk, or spectroscopic combinations: count the fitted orbit only
            add(f(r['period']), 'astrometry' if 'Orbital' in r['solution_type'] else 'velocity', True)
            if r['solution_type'] in ('SB1SB1', 'SB2SB1'):
                add(f(r['period2']), 'velocity', True)
    for r in TB[sid]:
        t = r['solution_type']
        kind = 'velocity' if t.startswith('SB') else ('both' if 'Spectro' in t else 'astrometry')
        add(f(r['period']), kind, t != 'OrbitalPoorlyConstrained')
    for o in found:
        kinds = o['kinds']
        o['two_kinds'] = 'both' in kinds or {'astrometry', 'velocity'} <= kinds
        o['settled'] = o['period'] <= BASELINE_D
        # an orbit counts when it is shorter than Gaia's time span and either well fitted or seen in two kinds of data
        o['counts'] = bool(o['settled'] and (o['ok_fit'] or o['two_kinds']))
        o['kinds'] = sorted(kinds)
    return sorted(found, key=lambda o: o['period'])


def best_astrometry(sid):
    """Parallax and proper motion from the orbit fit (not the single-star fit)."""
    for r in MU[sid]:
        if f(r['parallax']):
            return r
    rows = [r for r in TB[sid] if f(r['parallax'])]
    return max(rows, key=lambda r: f(r['significance']) or 0) if rows else None


def systemic_rv(sid):
    for r in TB[sid]:
        if f(r['center_of_mass_velocity']) is not None:
            return f(r['center_of_mass_velocity']), f(r['center_of_mass_velocity_error']), 'orbit fit'
    for r in RV[sid]:
        if r['has_systemic_rv'] in ('true', 'True', '1') and f(r['radial_velocity_sys']) is not None:
            return f(r['radial_velocity_sys']), f(r['radial_velocity_sys_error']), 'Gaia systemic'
    return None, None, 'unmeasured'


def total_mass(sid):
    """Sum of the star masses Gaia lists; None if Gaia lists none."""
    best = None
    for r in MA[sid]:
        m1, m2 = f(r['m1']), f(r['m2'])
        if m2 is None and f(r['m2_lower']) is not None and f(r['m2_upper']) is not None:
            m2 = 0.5 * (f(r['m2_lower']) + f(r['m2_upper']))
        if m1 and m2:
            best = max(best or 0, m1 + m2)
    return best


def ma01_ratio(e_out, q_out=0.3):
    r = 2.8 * ((1 + q_out) * (1 + e_out) / math.sqrt(1 - e_out)) ** 0.4 / (1 - e_out)
    return r ** 1.5 / math.sqrt(1 + q_out)


out = []
for p in D['pairs']:
    m, t = p['m_id'], p['t_id']
    res = dict(m_id=m, t_id=t, sep_arcsec=p['sep_arcsec'], dist_pc=p['dist_pc'], tests={}, notes=[])
    T = res['tests']
    T['separation'] = 'pass' if p['sep_arcsec'] >= MIN_SEP else 'fail'
    am, at = best_astrometry(m), best_astrometry(t)
    if am and at and f(am['parallax_error']) and f(at['parallax_error']):
        z = abs(f(am['parallax']) - f(at['parallax'])) / math.hypot(f(am['parallax_error']), f(at['parallax_error']))
        res['parallax_sigma'] = round(z, 2); T['same_distance'] = 'pass' if z <= 3 else 'fail'
    else:
        T['same_distance'] = 'unmeasured'
    om, ot = orbits(m), orbits(t)
    res['m_orbits'], res['t_orbits'] = om, ot
    res['stars_claimed'] = 2 + len(om) + len(ot)
    res['stars_counted'] = 2 + sum(o['counts'] for o in om) + sum(o['counts'] for o in ot)
    T['orbits_settled'] = 'pass' if all(o['counts'] for o in om + ot) else 'fail'
    T['no_shared_period'] = 'fail' if any(same(a['period'], b['period']) for a in om for b in ot) else 'pass'
    # stability of the first star's two orbits (Mardling & Aarseth 2001, outer mass ratio 0.3 assumed)
    mult = [r for r in MU[m] if r['solution_type'] == 'OrbitalAlternativeMultiple'][0]
    P1, P2 = f(mult['period']), f(mult['period2'])
    pl, ps = max(P1, P2), min(P1, P2)
    e_out = f(mult['eccentricity']) if P1 >= P2 else f(mult['eccentricity2'])
    if e_out is not None and e_out < 1:
        crit = ma01_ratio(e_out); res['period_ratio'] = round(pl / ps, 1); res['period_ratio_needed'] = round(crit, 1)
        T['stable'] = 'pass' if pl / ps > crit else 'fail'
    else:
        T['stable'] = 'unmeasured'
    # full 3D speed difference against the escape speed at the projected separation
    dv_t = KMS * math.hypot(f(am['pmra']) - f(at['pmra']), f(am['pmdec']) - f(at['pmdec'])) / (0.5 * (f(am['parallax']) + f(at['parallax']))) if am and at else None
    vm, em, sm = systemic_rv(m); vt, et, st = systemic_rv(t)
    mm, mt = total_mass(m), total_mass(t)
    res['dv_tan_kms'] = None if dv_t is None else round(dv_t, 2)
    res['rv_sources'] = [sm, st]
    if None in (dv_t, vm, vt, mm, mt):
        T['bound_3d'] = 'unmeasured'
        res['notes'].append('3D speed test unmeasured: ' + ', '.join(n for n, v in (('sideways speed', dv_t), ('line-of-sight speed of first star', vm), ('line-of-sight speed of second star', vt), ('mass of first star', mm), ('mass of second star', mt)) if v is None) + ' missing')
    else:
        dv = math.hypot(dv_t, vm - vt); a_au = p['sep_arcsec'] * 1000 / (0.5 * (f(am['parallax']) + f(at['parallax'])))
        vesc = math.sqrt(2 * 4 * math.pi ** 2 * (mm + mt) / a_au) * KMS
        res.update(dv_los_kms=round(vm - vt, 2), dv_3d_kms=round(dv, 2), v_esc_kms=round(vesc, 2), total_mass_msun=round(mm + mt, 2), proj_sep_au=round(a_au))
        T['bound_3d'] = 'pass' if dv < vesc else 'fail'
    # velocity data mixed with the neighbour's light?
    fr = []
    for sid in (m, t):
        for r in RV[sid]:
            n, d = f(r['rv_nb_transits']), f(r['rv_nb_deblended_transits'])
            if n:
                fr.append(round((d or 0) / n, 2))
            if (f(r['scan_angle_signal_significance']) or 0) >= 3:
                res['notes'].append(f'velocity of {sid} changes with scan direction ({f(r["scan_angle_signal_significance"]):.1f} sigma): light from the neighbour')
    res['deblended_fraction'] = fr
    T['velocity_clean'] = 'unmeasured' if not fr else ('pass' if max(fr) <= 0.5 else 'fail')
    res['in_dr3_orbit_table'] = sorted({r['source_id'] for sid in (m, t) for r in DR3[sid]})
    res['g_mag'] = [f(SRC[m]['phot_g_mean_mag']), f(SRC[t]['phot_g_mean_mag'])]
    hard = ('separation', 'same_distance', 'orbits_settled', 'no_shared_period', 'stable')
    fails = [k for k, v in T.items() if v == 'fail']
    res['label'] = 'holds in the cheap tests' if not fails and all(T[k] == 'pass' for k in hard) else ('doubtful: ' + ', '.join(fails) if fails else 'not settled')
    out.append(res)
    print(m, t, res['label'], '| stars', res['stars_counted'], 'of', res['stars_claimed'], '|', {k: v for k, v in T.items()})
json.dump(out, open('data/fourteen_tests.json', 'w'), indent=1, default=list)
with open('data/fourteen_tests.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    keys = list(out[0]['tests'])
    w.writerow(['first_star', 'second_star', 'sep_arcsec', 'dist_pc', 'stars_counted', 'stars_claimed', 'label'] + keys + ['dv_3d_kms', 'v_esc_kms'])
    for r in out:
        w.writerow([r['m_id'], r['t_id'], r['sep_arcsec'], r['dist_pc'], r['stars_counted'], r['stars_claimed'], r['label']] + [r['tests'][k] for k in keys] + [r.get('dv_3d_kms', ''), r.get('v_esc_kms', '')])
print(collections.Counter(r['label'].split(':')[0] for r in out))
