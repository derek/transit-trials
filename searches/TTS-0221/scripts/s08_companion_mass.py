"""Mass of the unseen star from Gaia DR3's SB1 orbit (data/nss_and_controls.json numbers): mass function
f = 1.0361e-7 K^3 P (1-e^2)^1.5 (solar masses, K in km/s, P in days), solved for M2 with the orbit edge-on (it eclipses),
for the main star's TIC mass 1.285 (TTS-0196 data/sample.csv) and +-0.07 either side."""
import json
from scipy.optimize import brentq
K, P, e = 57.08816, 4.205175, 0.0354
f = 1.0361e-7 * K ** 3 * P * (1 - e ** 2) ** 1.5
out = dict(mass_function=f, M2_for_M1={str(m): brentq(lambda x: x ** 3 / (m + x) ** 2 - f, 0.01, 5) for m in (1.215, 1.285, 1.355)})
json.dump(out, open('data/companion_mass.json', 'w'), indent=1); print(out)
