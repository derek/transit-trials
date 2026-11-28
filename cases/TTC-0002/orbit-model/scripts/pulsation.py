"""The bright pair's own brightness changes outside eclipse, and how they could disturb eclipse timing.
Kliapets et al. 2025 (A&A 703, A240) list this star as a likely gamma Dor / delta Sct hybrid with signals at
0.50 and 8.59 cycles/day. Here: (1) remove the pair's orbital harmonics (ellipsoidal shape, reflection) and a slow
trend per half-sector, (2) periodogram of what is left, all sectors together and per sector, (3) per sector, the
5 strongest signals between 0.08 and 10 cycles/day (orbital harmonics excluded) are fitted as sines and saved, so
prep.py ... prewhiten can subtract them before the eclipses are cut out.  Output: ../data/pulsation.json"""
import os, sys, json; WORK = os.environ.get('T3_WORK', 'work')
import numpy as np
from astropy.timeseries import LombScargle
HERE = os.path.dirname(os.path.abspath(__file__))
z = np.load(WORK+'/lc2min.npz'); t, f, s = z['t'], z['f'], z['s']
zw = np.load(WORK+'/windows.npz'); P, T0 = float(zw['P']), float(zw['T0']); forb = 1/P
ph = ((t-T0)/P+0.25) % 1-0.25; oot = (np.abs(ph) > 0.03) & (np.abs(ph-0.5) > 0.03)
res = np.full(len(t), np.nan)
def design(tt, seg, nh=6):
    cols = []
    for k in range(1, nh+1): cols += [np.cos(2*np.pi*k*(tt-T0)/P), np.sin(2*np.pi*k*(tt-T0)/P)]
    for g in np.unique(seg):
        w = seg == g; x = np.where(w, (tt-tt[w].mean())/(np.ptp(tt[w])/2+1e-9), 0)
        for d in range(4): cols.append(np.where(w, x**d, 0))
    return np.array(cols).T
for S in np.unique(s):
    m = oot & (s == S); tt = t[m]; seg = (tt > np.median(tt)).astype(int)
    A = design(tt, seg); c, *_ = np.linalg.lstsq(A, f[m], rcond=None); res[m] = f[m]-A@c
ok = np.isfinite(res)
def peaks(tt, yy, lo, hi, n, sep=0.02, nf=200000):
    fr = np.linspace(lo, hi, nf); a = np.sqrt(4*LombScargle(tt, yy).power(fr, normalization='psd')/len(tt))
    out = []
    for j in np.argsort(a)[::-1]:
        if all(abs(fr[j]-q) > sep for q, _ in out) and min(abs(fr[j]/forb-np.round(fr[j]/forb)), 9) > 0.05: out.append((float(fr[j]), float(a[j])))
        if len(out) == n: break
    return out, float(np.median(a))
allpk, med = peaks(t[ok], res[ok], 0.08, 40, 12, nf=800000)
fr = np.linspace(8.4, 8.8, 20000); a859 = np.sqrt(4*LombScargle(t[ok], res[ok]).power(fr, normalization='psd')/ok.sum())
fr2 = np.linspace(0.45, 0.55, 20000); a050 = np.sqrt(4*LombScargle(t[ok], res[ok]).power(fr2, normalization='psd')/ok.sum())
# the 0.50 c/d signal before removing orbital harmonics (2 x orbital frequency = ellipsoidal shape of the stars)
raw = np.full(len(t), np.nan)
for S in np.unique(s):
    m = oot & (s == S); tt = t[m]; seg = (tt > np.median(tt)).astype(int); A = design(tt, seg, nh=0)
    c, *_ = np.linalg.lstsq(A, f[m], rcond=None); raw[m] = f[m]-A@c
okr = np.isfinite(raw); a050raw = np.sqrt(4*LombScargle(t[okr], raw[okr]).power(fr2, normalization='psd')/okr.sum())
per = {}; persec_pk = {}
for S in np.unique(s):
    m = ok & (s == S); pk, _ = peaks(t[m], res[m], 0.08, 10, 5, sep=0.04, nf=40000)
    A = np.array(sum([[np.cos(2*np.pi*q*t[m]), np.sin(2*np.pi*q*t[m])] for q, _ in pk], [])).T
    c, *_ = np.linalg.lstsq(A, res[m], rcond=None)
    per[str(int(S))] = [[q, float(c[2*i]), float(c[2*i+1])] for i, (q, _) in enumerate(pk)]
    persec_pk[str(int(S))] = [[round(q, 4), round(a*1e6, 1)] for q, a in pk]
out = dict(made_by='cases/TTC-0002/orbit-model/scripts/pulsation.py', sectors=len(per),
    orbital_frequency=forb,
    all_sectors_top_peaks_cd_ppm=[[round(q, 5), round(a*1e6, 1)] for q, a in allpk], median_amplitude_ppm=med*1e6,
    near_8p59_max=dict(freq=float(fr[np.argmax(a859)]), amp_ppm=float(a859.max()*1e6)),
    near_0p50_after_orbital_harmonics_removed=dict(freq=float(fr2[np.argmax(a050)]), amp_ppm=float(a050.max()*1e6)),
    near_0p50_before=dict(freq=float(fr2[np.argmax(a050raw)]), amp_ppm=float(a050raw.max()*1e6), twice_orbital_frequency=2*forb),
    per_sector_top5_cd_ppm=persec_pk, per_sector_sines=per)
json.dump(out, open(os.path.join(HERE, '..', 'data', 'pulsation.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ('per_sector_sines', 'per_sector_top5_cd_ppm')}, indent=1))
