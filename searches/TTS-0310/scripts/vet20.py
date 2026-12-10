"""Q-0122: cheap checks on the 20 strongest Gaia-tilt mismatch leads of TTS-0269 (rule: tilt error <=2 deg, >=45 deg from edge-on).
Run from searches/TTS-0310. Reuses TTS-0269/data (leads file, orbits near TOI hosts)."""
import pandas as pd, json, sys
sys.path.insert(0, '/opt/dv/lib/python3.13/site-packages')
from transit import known
L = pd.read_csv('../TTS-0269/data/tilt_mismatch_leads.csv')
L = L[(L.inclination_error <= 2) & (L.tilt >= 45)].copy()
toi = pd.read_csv('/mnt/project-files/shared-data/lists/exofop_toi/2026-12-08.csv')
orb = pd.read_csv('../TTS-0269/data/dr4_orbits_near_toi_hosts.csv')
rows = []
for _, r in L.iterrows():
    t = toi[toi['TIC ID'] == r.tic]
    t1 = t[t['TOI'] == r.TOI]
    o = orb[orb.source_id == r.source_id]
    others = o[o.solution_type != r.solution_type]
    d = dict(TOI=r.TOI, tic=r.tic, sol=r.solution_type, tilt=round(r.tilt, 1), tilt_err=round(r.inclination_error, 2), gaia_P=round(r.period, 1), toi_P=round(r.P, 4), rp=r.rp)
    d['tfopwg'] = t1['TFOPWG Disposition'].iloc[0] if len(t1) else None
    d['tess_disp'] = r.disp
    d['n_toi_same_star'] = len(t)
    d['depth_ppm'] = t1['Depth (ppm)'].iloc[0] if len(t1) else None
    d['comments'] = str(t1['Comments'].iloc[0])[:100] if len(t1) else None
    d['other_gaia_solutions'] = '; '.join('%s inc=%.0f±%.0f P=%.0f' % (x.solution_type, x.inclination, x.inclination_error, x.period) for x in others.itertuples())
    try:
        k = known.for_star(int(r.tic)); d['tce_periods'] = k['tce_periods']; d['known_names'] = k['names']
    except Exception as e:
        d['tce_periods'] = None; d['known_names'] = 'ERR ' + str(e)[:60]
    rows.append(d)
pd.DataFrame(rows).to_csv('data/vet20_step1.csv', index=False)
print(pd.DataFrame(rows).drop(columns=['comments']).to_string())
