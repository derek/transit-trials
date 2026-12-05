"""Plain class per measured star (real run), from matches.csv + catalogues.csv + fold.csv. Writes stars.csv.
Known = TESS EB catalogue, VSX object within 3" whose period matches (n/m<=10, 0.3%) or is an eclipsing type,
or a TOI/CTOI/SPOC TCE at a matching period. Neighbour = VSX object 3-120" at a matching period."""
import json, re, numpy as np, pandas as pd
S = pd.read_csv('sample.csv'); C = pd.read_csv('catalogues40.csv').set_index('tic')
M = pd.read_csv('matches.csv'); F = pd.DataFrame(columns=['tic']).set_index('tic')
num = json.load(open('numbers.json')); unm = {int(t): e for t, e in num['unmeasured_list']}
def match(P, Q, tol=0.003):
    return any(abs(P * m / (Q * n) - 1) < tol for n in range(1, 11) for m in range(1, 11))
def vsx(s):
    out = []
    for part in str(s).split(' | '):
        m = re.search(r'^(.*) \[(.*)\] P=([0-9.na]+) sep=([0-9]+)"', part)
        if m: out.append((m.group(1), m.group(2), float(m.group(3)) if m.group(3) != 'nan' else np.nan, float(m.group(4))))
    return out
rows = []
for r in S.itertuples():
    tic = int(r.tic); row = dict(tic=tic, source_id_dr4=str(r.source_id), solution_type=r.solution_type, gaia_P=r.period,
                                 gaia_P_err=r.period_error, incl=r.inclination, G=r.phot_g_mean_mag, Tmag=r.Tmag)
    if tic in unm:
        row.update(cls='unmeasured', why=unm[tic]); rows.append(row); continue
    m = M[(M.tic == tic) & ~M.invert].sort_values('sde', ascending=False)
    if not len(m):
        row.update(cls='no dips at Gaia period', why=''); rows.append(row); continue
    c = C.loc[tic]
    b = m.iloc[0]; Po = b.P * (2 if b.which == 'P/2' else 1)
    row.update(P_tess=b.P, which=b.which, P_orbit_tess=Po, sde=b.sde, mode=b['mode'], depth=b.depth, dur_h=b.dur_h)
    if tic in F.index:
        f = F.loc[tic]; row.update({k: f.get(k) for k in ('ecl1_depth', 'ecl1_n', 'ecl2_depth', 'ecl2_n')})
    tp = [float(x) for x in str(c.get('tce_periods')).split(';') + str(c.get('known_periods')).split(';') if x not in ('', 'nan')]
    v = vsx(c.get('vsx'))
    on = [x for x in v if x[3] <= 3 and ((x[2] == x[2] and match(Po, x[2])) or x[1].startswith('E'))]
    near = [x for x in v if x[3] > 3 and x[2] == x[2] and match(Po, x[2])]
    tm = [q for q in tp if match(Po, q)]
    if bool(c.get('in_tess_eb_cat')):
        cls, why = 'known eclipsing binary', 'TESS eclipsing-binary catalogue (Prsa+2022)'
    elif isinstance(c.get('tess10k'), str) and c.get('tess10k'):
        cls, why = 'known eclipsing binary', c.get('tess10k')
    elif isinstance(c.get('swasp'), str) and c.get('swasp'):
        cls, why = 'known eclipsing binary', c.get('swasp')
    elif on:
        cls, why = 'known eclipsing binary', f'VSX {on[0][0]} [{on[0][1]}] P={on[0][2]}'
    elif near:
        cls, why = 'light from a known variable nearby', f'VSX {near[0][0]} P={near[0][2]} {near[0][3]:.0f}" away'
    elif tm:
        cls, why = 'known to NASA (TOI/TCE)', f'TOI/CTOI/TCE period {tm[0]:.5f} d'
    else:
        cls, why = 'uncatalogued eclipses at Gaia period (lead)', ''
    stat = [c.get('known_status'), c.get('vsx_status'), c.get('xmatch_status', 'UNMEASURED not run')]
    if cls.startswith('uncatalogued') and any(str(s) != 'measured' for s in stat):
        why = 'catalogue check incomplete: ' + '; '.join(str(s) for s in stat)
    row.update(cls=cls, why=why, vsx=c.get('vsx')); rows.append(row)
O = pd.DataFrame(rows); O.to_csv('stars.csv', index=False)
print(O.cls.value_counts().to_string())
pd.set_option('display.width', 250)
print(O[O.cls.str.startswith('uncat')][['tic', 'gaia_P', 'P_orbit_tess', 'which', 'depth', 'dur_h', 'sde', 'ecl1_depth', 'ecl2_depth', 'ecl1_n', 'G', 'why']].to_string())
