"""Step 5: cheap pair tests for each of the 50 unlisted pairs (same rules as TTS-0251 s03_tests.py, written before the results were read):
  separation >= 2.5 arcsec (closer, the neighbour's light can fake a wobble); same distance within 3 sigma;
  bound: sideways speed difference below escape speed of the total mass (Gaia masses where listed, else 2.0 Msun assumed, flagged);
  3D bound: also the line-of-sight difference, when both stars have a systemic velocity (orbit fit or Gaia's);
  velocity clean: under half of each star's velocity transits needed deblending.
A missing value is 'unmeasured', never a pass."""
import sys, json, math, collections
sys.path.insert(0, 'searches/TTS-0284/control/scripts')
from common import tap, f, KMS

D = json.load(open('searches/TTS-0284/control/data/pairs.json'))
stars = D['stars']; inl = '(' + ','.join(stars) + ')'
G = {r['source_id']: r for r in tap(f"SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmdec FROM gaiadr4.gaia_source WHERE source_id IN {inl}")[0]}
RV = {r['source_id']: r for r in tap(f"SELECT source_id,rv_nb_transits,rv_nb_deblended_transits,has_systemic_rv,radial_velocity_sys,radial_velocity_single FROM gaiadr4.all_source_rvs WHERE source_id IN {inl}")[0]}
CM = collections.defaultdict(list)
for r in tap(f"SELECT source_id,center_of_mass_velocity FROM gaiadr4.nss_two_body_orbit WHERE source_id IN {inl}")[0]:
    if f(r['center_of_mass_velocity']) is not None:
        CM[r['source_id']].append(f(r['center_of_mass_velocity']))
MS = collections.defaultdict(float)
for r in tap(f"SELECT source_id,m1,m2,m2_lower,m2_upper FROM gaiadr4.nss_masses WHERE source_id IN {inl}")[0]:
    m1 = f(r['m1']) or 0; m2 = f(r['m2']) or (0.5 * ((f(r['m2_lower']) or 0) + (f(r['m2_upper']) or 0)))
    MS[r['source_id']] = max(MS[r['source_id']], m1 + m2)


def vsys(s):
    if CM[s]:
        return CM[s][0]
    r = RV.get(s)
    if r and r['has_systemic_rv'] in ('true', 'True') and f(r['radial_velocity_sys']) is not None:
        return f(r['radial_velocity_sys'])
    return None


out = {}
META = json.load(open('searches/TTS-0284/control/data/meta.json'))
for idx, (a, b, _) in enumerate(D['pairs']):
    ga, gb = G.get(a), G.get(b); T = {}; n = {}
    if not ga or not gb or None in (f(ga['parallax']), f(gb['parallax'])):
        out[str(idx + 1)] = dict(tests={k: 'unmeasured' for k in ('separation', 'same_distance', 'bound_sideways', 'bound_3d', 'velocity_clean')}); continue
    pa, pb = f(ga['parallax']), f(gb['parallax'])
    sep = META[idx]['sep']   # control: separation measured from the SHIFTED first-star position
    T['separation'] = 'pass' if sep >= 2.5 else 'fail'
    z = abs(pa - pb) / math.hypot(f(ga['parallax_error']), f(gb['parallax_error'])); T['same_distance'] = 'pass' if z <= 3 else 'fail'
    pm = 0.5 * (pa + pb); a_au = sep * 1000 / pm
    dvt = KMS * math.hypot(f(ga['pmra']) - f(gb['pmra']), f(ga['pmdec']) - f(gb['pmdec'])) / pm
    mass = (MS[a] + MS[b]) if (MS[a] and MS[b]) else 2.0
    n['mass_assumed'] = not (MS[a] and MS[b])
    vesc = math.sqrt(2 * 4 * math.pi ** 2 * mass / a_au) * KMS
    T['bound_sideways'] = 'pass' if dvt < vesc else 'fail'
    va, vb = vsys(a), vsys(b)
    if va is None or vb is None:
        T['bound_3d'] = 'unmeasured'
    else:
        T['bound_3d'] = 'pass' if math.hypot(dvt, va - vb) < vesc else 'fail'; n['dv_los'] = round(va - vb, 2); n['dv_3d'] = round(math.hypot(dvt, va - vb), 2)
    fr = []
    for s in (a, b):
        r = RV.get(s)
        if r and f(r['rv_nb_transits']):
            fr.append(round((f(r['rv_nb_deblended_transits']) or 0) / f(r['rv_nb_transits']), 2))
    T['velocity_clean'] = 'unmeasured' if len(fr) < 2 else ('pass' if max(fr) <= 0.5 else 'fail')
    n.update(sep_arcsec=round(sep, 2), proj_au=round(a_au), dist_pc=round(1000 / pm, 1), parallax_sigma=round(z, 2), dv_tan=round(dvt, 2), v_esc=round(vesc, 2), deblended=fr)
    out[str(idx + 1)] = dict(tests=T, numbers=n)
json.dump(out, open('searches/TTS-0284/control/data/pair_tests.json', 'w'), indent=1)
c = collections.Counter(v for p in out.values() for k, v in p['tests'].items())
print(c)
for t in ('separation', 'same_distance', 'bound_sideways', 'bound_3d', 'velocity_clean'):
    print(t, collections.Counter(p['tests'][t] for p in out.values()))
