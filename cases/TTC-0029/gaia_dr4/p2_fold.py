"""P2 for Pendulum, Cinder, Tandem: fold Gaia DR4 G epochs on the written schedule (T0 + n P, BTJD) plus the DR4
orbit's light-travel delay; snapshots in the central 80% of the eclipse (eclipse length = written time fraction x P)
against the rest (more than one eclipse length away). Written lines: Pendulum >= 1.5%, Cinder >= 1%, Tandem >= 2%."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/transit-trials/searches/TTS-0073/scripts'); import orbit
W = '/mnt/project-files/zenodo-dr4-checks/wave2/'
D4 = pd.read_csv(W + 'data2/t_nss_two_body_orbit.csv'); G4 = pd.read_csv(W + 'data2/t_gaia_source.csv').set_index('source_id')
S = {'Pendulum': (5192002208254064768, 1602.3026, 1.123076, 0.11, 0.03, 0.015),
     'Cinder': (2559471861814060672, 1386.4843, 0.944333, 0.07, 0.02, 0.01),
     'Tandem': (5444579584143402624, 1546.4954, 2.097977, 0.09, 0.045, 0.02)}
out = {}
for name, (sid, T0, P, frac, expect, line) in S.items():
    E = pd.read_csv(W + f'dl/epoch_photometry_{sid}.csv'); E = E[np.isfinite(E.g_flux) & (E.g_flux > 0)]
    btjd = E.g_obs_time.values + 2455197.5 - 18.6/86400 - 2457000
    r = D4[D4.source_id == sid].iloc[0]; plx = G4.loc[sid, 'parallax']
    e = r.eccentricity; tp = 936.875 + r.t_periastron
    if np.isfinite(r.semi_amplitude_primary): a1 = r.semi_amplitude_primary*r.period*86400*np.sqrt(1-e*e)/(2*np.pi)/1.495978707e8
    else: a1 = r.semi_major_axis*np.sin(np.radians(r.inclination))/plx
    pr = dict(P=r.period, tp=tp, e=e, w=r.arg_periastron, A_s=a1*orbit.AU_LIGHT_S)
    dly = orbit.delay(btjd, pr)/86400
    ph = ((btjd - dly - T0)/P + 0.5) % 1 - 0.5
    T14 = frac*P; dt = ph*P
    inn = np.abs(dt) < 0.4*T14; out_ = np.abs(dt) > T14
    f = E.g_flux.values; ref = np.median(f[out_]); rel = 1 - f/ref
    sc = 1.4826*np.median(np.abs(rel[out_] - np.median(rel[out_])))
    res = dict(n=int(len(f)), n_in=int(inn.sum()), n_out=int(out_.sum()), out_scatter=sc, delay_ptp_min=float(np.ptp(dly)*1440),
               expected=expect, line=line)
    if inn.sum():
        m = rel[inn].mean(); er = np.std(rel[inn], ddof=1)/np.sqrt(inn.sum()) if inn.sum() > 1 else sc
        er = max(er, sc/np.sqrt(inn.sum()))
        res.update(in_depths=[round(x, 4) for x in rel[inn]], depth_mean=m, depth_err=er,
                   outcome='confirmed' if m - 2*er >= line else ('missed' if m + 3*er < line else 'unmeasured'))
    out[name] = res
print(json.dumps(out, indent=1, default=float))
