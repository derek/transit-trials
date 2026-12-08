"""Step 4: the Swarm Method catalogue. Reads the refit results (data/refit/*.json), Gaia's own orbit and mass rows for the
100 stars, and the pair list, and writes data/swarm_catalog.json / .csv.

STAR-COUNT RULES (written 7 Dec 2026 before the refit results were read; applied to every pair alike):
  every Gaia source counts as 1 star;
  every distinct orbit around it adds 1 body ('companion'). A companion is
    SOLID    if our own refit recovered an orbit of that period (within 15%, beats all shuffled copies, closes inside the data),
             or Gaia's solution for it has significance >= 20 in the orbit table (then flagged 'Gaia only, not refit' when we could not refit);
    POSSIBLE if Gaia lists the orbit (or a trend) but neither condition holds, or our fit found it but period disagrees with Gaia by >15%;
  two Gaia rows within 15% in period are the same orbit.
  A trend only ('OrbitalAlternativeAcceleration/Jerk' with no orbit and no refit support) adds nothing to SOLID and 1 to POSSIBLE.
  RULE ADDED 8 Dec 2026 after the first run, motivated by pair SWM-002 (its one long orbit appeared as three rows: Orbital 2,059 d, Jerk
  1,176 d and our 1,387 d, counted as three bodies): a trend row ('OrbitalAlternativeAcceleration/Jerk') is the curvature of an orbit, so it
  is dropped when the same star has any orbit row, and counts as one POSSIBLE body when it is the star's only row. SOLID counts never
  change with this rule; the CSV keeps the count under the old rule as stars_possible_unmerged.
  A companion whose Gaia upper mass limit is under 0.08 Msun is flagged 'maybe not a star'. Counts are bodies, not resolved stars.
"""
import sys, json, glob, csv, collections
sys.path.insert(0, 'searches/TTS-0254/scripts')
from common import tap, f

D = json.load(open('searches/TTS-0254/data/unlisted_pairs.json'))
pairs = D['pairs']
stars = D['stars']
REF = {}
for p in glob.glob('searches/TTS-0254/data/refit/*.json'):
    REF.update(json.load(open(p)))
inl = '(' + ','.join(stars) + ')'
rows = {}
for key, q in {
    'two': f"SELECT source_id,solution_type,period,eccentricity,significance FROM gaiadr4.nss_two_body_orbit WHERE source_id IN {inl}",
    'multi': f"SELECT source_id,solution_type,period,period2,significance FROM gaiadr4.nss_multiple_orbits WHERE source_id IN {inl}",
    'mass': f"SELECT source_id,combination_method,m1,m2,m2_lower,m2_upper FROM gaiadr4.nss_masses WHERE source_id IN {inl}",
    'src': f"SELECT source_id,parallax,phot_g_mean_mag,ra,dec FROM gaiadr4.gaia_source WHERE source_id IN {inl}",
}.items():
    rows[key], _ = tap(q)
by = lambda k: collections.defaultdict(list, {s: [r for r in rows[k] if r['source_id'] == s] for s in stars})
TWO, MULTI, MASS, SRC = by('two'), by('multi'), by('mass'), by('src')


def same(a, b):
    return a and b and abs(a - b) / max(a, b) <= 0.15


def companions(sid):
    gaia = []     # (period, significance, type)
    for r in TWO[sid]:
        if f(r['period']) and r['solution_type'] != 'OrbitalPoorlyConstrained' or (f(r['period']) and not gaia):
            gaia.append((f(r['period']), f(r['significance']) or 0, r['solution_type']))
    for r in MULTI[sid]:
        for k in ('period', 'period2'):
            if f(r[k]):
                gaia.append((f(r[k]), f(r['significance']) or 0 if r['solution_type'] == 'OrbitalAlternativeMultiple' else (f(r['significance']) or 0), r['solution_type']))
    groups = []
    for per, sig, typ in sorted(gaia):
        for g in groups:
            if same(g['period'], per):
                g['sig'] = max(g['sig'], sig); g['types'].add(typ); break
        else:
            groups.append(dict(period=per, sig=sig, types={typ}))
    ref = REF.get(sid)
    out = []
    refit_used = False
    for g in groups:
        trend_only = all(t.startswith('OrbitalAlternativeAcceleration') or t.startswith('OrbitalAlternativeJerk') for t in g['types'])
        status, why = 'POSSIBLE', 'Gaia lists it, no refit support'
        if ref and ref.get('status') == 'measured' and ref.get('orbit_recovered') and same(ref['period'], g['period']):
            status, why = 'SOLID', f"our refit {ref['period']:.1f} d beats all shuffles"; refit_used = True
        elif g['sig'] >= 20 and not trend_only:
            status, why = 'SOLID', f"Gaia significance {g['sig']:.0f}" + ('' if ref and ref.get('status') == 'measured' else ' (Gaia only, not refit)')
        elif ref and ref.get('status') == 'measured' and ref.get('orbit_recovered'):
            why = f"Gaia {g['period']:.0f} d, our refit {ref['period']:.0f} d disagree by more than 15%"
        out.append(dict(period=round(g['period'], 2), gaia_significance=round(g['sig'], 1), status=status, why=why, trend_only=trend_only))
    # an orbit our refit found that Gaia does not list at all
    if ref and ref.get('status') == 'measured' and ref.get('orbit_recovered') and not any(same(ref['period'], g['period']) for g in groups):
        out.append(dict(period=round(ref['period'], 2), gaia_significance=0.0, status='SOLID', why='our refit only (Gaia lists no such period)'))
    # mass of the companion, if Gaia gave one
    ms = [(f(r['m1']), f(r['m2']), f(r['m2_lower']), f(r['m2_upper'])) for r in MASS[sid]]
    return out, ms, ref


def merged(cs):
    """New rule: drop trend-only rows when the star has an orbit row."""
    orbit_rows = [c for c in cs if not c.get('trend_only')]
    return orbit_rows if orbit_rows else cs[:1]


cat = []
for i, (a, b, mtype) in enumerate(sorted(pairs, key=lambda p: (min(p[0], p[1]))), 1):
    ca, ma, ra_ = companions(a); cb, mb, rb_ = companions(b)
    solid = 2 + sum(c['status'] == 'SOLID' for c in ca + cb)
    unmerged = solid + sum(c['status'] == 'POSSIBLE' for c in ca + cb)
    ca, cb = merged(ca), merged(cb)
    possible = solid + sum(c['status'] == 'POSSIBLE' for c in ca + cb)
    low = [m for m in ma + mb if m[3] is not None and m[3] < 0.08]
    cat.append(dict(id=f'SWM-{i:03d}', star_a=a, star_b=b, stars_solid=solid, stars_possible=possible, stars_possible_unmerged=unmerged,
                    a=dict(companions=ca, masses=ma, refit=ra_), b=dict(companions=cb, masses=mb, refit=rb_),
                    refit_measured=sum(1 for r in (ra_, rb_) if r and r.get('status') == 'measured'),
                    maybe_not_a_star=bool(low)))
json.dump(cat, open('searches/TTS-0254/data/swarm_catalog.json', 'w'), indent=1)
with open('searches/TTS-0254/data/swarm_catalog.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['id', 'gaia_dr4_star_a', 'gaia_dr4_star_b', 'stars_solid', 'stars_possible', 'stars_possible_unmerged', 'refit_measured_of_2', 'maybe_not_a_star'])
    for c in cat:
        w.writerow([c['id'], c['star_a'], c['star_b'], c['stars_solid'], c['stars_possible'], c['stars_possible_unmerged'], c['refit_measured'], c['maybe_not_a_star']])
print(collections.Counter((c['stars_solid'], c['stars_possible']) for c in cat))
