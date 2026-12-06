"""C-0007 follow-up: TIC 110107016. Load the light curve (TESS-SPOC, else QLP; loader copied from TTS-0212/0193),
mask the eclipses (7.0608 d, primary + secondary, from TTS-0194), and measure the wave with Lomb-Scargle per sector
(period, amplitude, does it stay the same?). Measures only."""
import json, sys, numpy as np
from astropy.timeseries import LombScargle
from transit import data
sys.path.insert(0, 'scripts'); from qlp_load import load
TIC = 110107016; P = 7.0608
L, SRC = load(TIC); g = data.good(L); t, f, s = L['t'][g], L['f'][g], L['s'][g]
print('source', SRC, 'sectors', np.unique(s), 'n', len(t))
# normalise per sector
fn = np.empty_like(f)
for q in np.unique(s): m = s == q; fn[m] = f[m] / np.nanmedian(f[m]) - 1
# find eclipse epoch: fold at P on a 2-hour high-pass-free basis: deepest 200-bin minimum
nb = 400; ph = (t / P) % 1; b = (ph * nb).astype(int)
y = np.array([np.nanmedian(fn[b == i]) if (b == i).any() else np.nan for i in range(nb)])
i0 = np.nanargmin(y); T0 = (i0 + 0.5) / nb * P
pp = ((t - T0) / P + 0.25) % 1 - 0.25
# secondary phase: deepest bin within 0.3-0.7
yy = np.roll(y, -i0); j = 120 + np.nanargmin(yy[120:280]); phsec = j / nb
ecl = (np.abs(pp) < 0.02) | (np.abs(pp - phsec) < 0.02)
print('T0', T0, 'secondary phase', phsec, 'primary/secondary bin depth ppm', yy[0]*1e6, yy[j]*1e6, 'masked', ecl.sum())
out = dict(tic=TIC, source=SRC, P_ecl=P, T0=float(T0), secondary_phase=float(phsec), n=int(len(t)), sectors={})
fr = np.linspace(0.05, 10, 200000)
for q in list(np.unique(s)) + ['all']:
    m = (~ecl) & ((s == q) if q != 'all' else True)
    tt, ff = t[m], fn[m]
    if len(tt) < 100: continue
    cad = float(np.median(np.diff(tt)) * 1440)
    ls = LombScargle(tt, ff); pw = ls.power(fr[fr < 0.5 / (cad / 1440)]); k = np.argmax(pw); nu = fr[k]
    mod = ls.model(tt, nu); amp = (mod.max() - mod.min()) / 2
    # second peak after removing first
    r = ff - mod; ls2 = LombScargle(tt, r); pw2 = ls2.power(fr[fr < 0.5 / (cad / 1440)]); k2 = np.argmax(pw2); nu2 = fr[k2]
    amp2 = (lambda mm: (mm.max() - mm.min()) / 2)(ls2.model(tt, nu2))
    out['sectors'][str(q)] = dict(n=int(m.sum()), span_d=float(tt.max() - tt.min()), cadence_min=cad, P1=float(1 / nu), semi_amp1_ppm=float(amp * 1e6),
                                 power1=float(pw[k]), P2=float(1 / nu2), semi_amp2_ppm=float(amp2 * 1e6), rms_ppm=float(np.std(ff) * 1e6))
    print(q, json.dumps(out['sectors'][str(q)]))
json.dump(out, open('data/lc_analysis.json', 'w'), indent=1)
np.save('data/lc.npy', np.stack([t, fn, s]))
