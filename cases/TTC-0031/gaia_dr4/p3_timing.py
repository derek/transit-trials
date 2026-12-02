"""P3 for Pendulum, Cinder, Tandem: refit the saved TTS-0073 eclipse times with Gaia DR4's orbit (gaia_fit, unchanged),
after reproducing the DR3 numbers with the DR3 rows. DR4 t_periastron taken relative to J2017.5 (BTJD 936.875);
DR3's relative to J2016.0 (BTJD 389.0), as in TTS-0073 orbit.py."""
import sys, json, numpy as np, pandas as pd
S = '/home/user/transit-trials/searches/TTS-0073'
sys.path.insert(0, S + '/scripts')
import orbit
import importlib.util
spec = importlib.util.spec_from_file_location('s02', S + '/scripts/s02_timing.py'); s02 = importlib.util.module_from_spec(spec)
sys.argv = ['x', '0']; spec.loader.exec_module(s02)
AUs = orbit.AU_LIGHT_S
def pr_dr4(r, plx):
    P = r.period; e = r.eccentricity; tp = 936.875 + r.t_periastron; w = r.arg_periastron
    if np.isfinite(r.semi_amplitude_primary):
        a1 = r.semi_amplitude_primary * P * 86400 * np.sqrt(1 - e*e) / (2*np.pi) / 1.495978707e8; sk = True
    else:
        a1 = r.semi_major_axis * np.sin(np.radians(r.inclination)) / plx; sk = False
    return dict(P=P, tp=tp, e=e, w=w, a1sini_AU=a1, A_s=a1*AUs, sign_known=sk, type=r.solution_type, what='DR4 ' + r.solution_type)
N = {'Pendulum': (324115214, 5192002208254064768), 'Cinder': (399694500, 2559471861814060672), 'Tandem': (54041318, 5444579584143402624)}
D4 = pd.read_csv('/mnt/project-files/zenodo-dr4-checks/wave2/data2/t_nss_two_body_orbit.csv')
G4 = pd.read_csv('/mnt/project-files/zenodo-dr4-checks/wave2/data2/t_gaia_source.csv').set_index('source_id')
D3 = pd.read_csv(S + '/data/gaia_orbits.csv')
out = {}
import os
only = os.environ.get('ONLY')
for name, (tic, sid) in N.items():
    if only and name != only: continue
    plx = G4.loc[sid, 'parallax']
    rows = [pr_dr4(r, plx) for _, r in D4[D4.source_id == sid].iterrows()]
    order = {'AstroSpectroSB1': 0, 'SB1': 1, 'Orbital': 2, 'OrbitalAlternative': 3}
    rows.sort(key=lambda p: order.get(p['type'], 9))
    s02.gaia_pred = lambda sid_, orbits=None, rows=rows: rows      # DR4 orbit instead of DR3; nothing else changed
    s02.D = '/tmp/claude-0/-home-user/c07343ce-b84a-5c1d-a35b-cf51e4d1492f/scratchpad/tts0073_dr4'
    os.makedirs(s02.D + '/timing', exist_ok=True)
    import shutil
    for f in ('leads.csv',): shutil.copy(f'{S}/data/{f}', s02.D)
    r = s02.main(tic)
    old = json.load(open(f'{S}/data/timing/{tic}.json'))
    out[name] = dict(dr3=[dict(type=g['type'], c=g['c'], c_err=g['c_err']) for g in old['gaia']],
                     dr4=r.get('gaia'), gaia_timing=r.get('gaia_timing'), why=r.get('gaia_timing_why'),
                     fake_c_max=r.get('fake_c_max'), injected_c1=r.get('injected_c1_recovered_median'),
                     n_main=r.get('n_main'), n_second=r.get('n_second'), sectors=r.get('sectors'), unmeasured=r.get('unmeasured'))
    print(name, json.dumps(out[name], default=float)[:1500], flush=True)
json.dump(out, open(f'/mnt/project-files/zenodo-dr4-checks/wave2/triples/p3_timing_{only or "all"}.json', 'w'), indent=1, default=float)
