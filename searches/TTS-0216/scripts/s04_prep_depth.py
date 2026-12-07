"""How deep does the 11% eclipse look after DIPLO's own light-curve preparation (periodic.prep, as TTS-0165 used)?"""
import json, numpy as np, inspect
from transit import data, periodic
P, T0 = 24.385158419872177, 1920.776820554116
L = data.load(165428213); st = data.star(165428213, gaia=False)
t, f, sd, _ = periodic.prep(L, invert=False, star=st)
ph = ((t - T0) / P + 0.5) % 1 - 0.5
m = np.abs(ph * P) < 0.2
raw_t = np.asarray(L['t']); raw_in = np.abs((((raw_t - T0) / P + 0.5) % 1 - 0.5) * P) < 0.2
out = {'prep_points_in_eclipse_core': int(m.sum()), 'raw_points_in_eclipse_core': int((raw_in & (np.asarray(L['q']) == 0)).sum()),
       'prep_depth_core': float(1 - np.nanmean(f[m])) if m.sum() else None, 'prep_sig': str(inspect.signature(periodic.prep))}
print(out); json.dump(out, open('data/prep_depth_165428213.json', 'w'), indent=1)
