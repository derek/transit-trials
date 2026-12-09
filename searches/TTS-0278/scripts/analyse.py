"""TTS-0278: is TIC 420114772's 0.24159 d signal pulsation or a second eclipsing pair? (Q-0026)
Run from the repo root: python searches/TTS-0278/scripts/analyse.py  (needs DIPLO + tools/hunt_kit.py)"""
import sys; sys.path.insert(0, 'tools')
import json, numpy as np, hunt_kit as hk
from astropy.timeseries import LombScargle
from scipy.ndimage import median_filter
TIC, PEB, PW = 420114772, 3.23484, 0.24159
L, src = hk.load(TIC, tesscut_dir='/tmp/q26/tc')
t, f, s = (np.array(L[k]) for k in ('t', 'f', 's')); m = np.isfinite(t) & np.isfinite(f); t, f, s = t[m], f[m], s[m]
for q in set(s): f[s == q] /= np.median(f[s == q])
ph = (t / PEB) % 1; k = ~((ph < .05) | (ph > .95) | ((ph > .41) & (ph < .53)))   # mask the 3.235 d eclipses
t, f, s = t[k], f[k], s[k]
for q in set(s):
    i = s == q; f[i] = f[i] - median_filter(f[i], size=721, mode='nearest')
ls = LombScargle(t, f); fr = np.linspace(.5, 60, 600000); p = ls.power(fr, method='fast')
out = {'source': src, 'points': int(len(t)), 'sectors': int(len(set(s))), 'peaks': []}
for i in np.argsort(p)[::-1]:
    if all(abs(fr[i] - x['freq']) > .03 for x in out['peaks']): out['peaks'].append({'freq': round(float(fr[i]), 4), 'period_d': round(1 / float(fr[i]), 5), 'power': round(float(p[i]), 3)})
    if len(out['peaks']) >= 8: break
w = (fr > 1 / PW - .05) & (fr < 1 / PW + .05); out['power_at_4.139_per_day'] = round(float(p[w].max()), 5); out['median_power'] = float(np.median(p))
out['ratio_main_freq_to_0.24159d_freq'] = round(out['peaks'][0]['freq'] * PW, 5)
def fold(P): b = np.floor(((t / P) % 1) * 12).astype(int); return [round(1e6 * float(np.mean(f[b == q]))) for q in range(12)]
out['fold_ppm_0.24159d'] = fold(PW); out['fold_ppm_main_period'] = fold(out['peaks'][0]['period_d'])
fq = out['peaks'][0]['freq']; ps = []
for q in sorted(set(s)):
    i = s == q
    if i.sum() > 1000: ps.append(round(float(LombScargle(t[i], f[i]).power(np.linspace(fq - .1, fq + .1, 200)).max()), 3))
out['main_peak_power_per_sector'] = ps
json.dump(out, open('searches/TTS-0278/data/analysis.json', 'w'), indent=1); print(json.dumps(out)[:1500])
