"""Third star's share of Gaia G-band light, for the light-centre (photocentre) wobble.
The third star is taken to be an ordinary main-sequence (K-type) dwarf. Absolute G magnitude from mass by
linear interpolation in an approximate dwarf sequence (M_V from the Pecaut & Mamajek dwarf table, G = V - 0.3
for K dwarfs), with +-0.4 mag allowed for that approximation, age and metallicity.
System absolute G: G 11.936 (Gaia DR3), parallax 1.482 mas (acceleration solution), extinction A_G 0.10 +- 0.10."""
import numpy as np
MASS = np.array([0.70, 0.73, 0.78, 0.82, 0.86, 0.88, 0.94, 1.00, 1.10])
MV = np.array([7.3, 7.0, 6.6, 6.4, 6.1, 5.9, 5.6, 5.0, 4.4])
def MG_of_mass(m): return np.interp(m, MASS, MV) - 0.3
def beta3(m3, rng=None, plx=1.482):
    rng = rng or np.random.default_rng(0)
    MGsys = 11.936 - (5 * np.log10(1000 / plx) - 5) - rng.uniform(0, 0.2)
    MG3 = MG_of_mass(m3) + rng.uniform(-0.4, 0.4)
    return 10 ** (-0.4 * (MG3 - MGsys))
if __name__ == '__main__':
    r = np.random.default_rng(1); b = np.array([beta3(0.835, r) for _ in range(4000)])
    print('beta3 for 0.835 Msun: %.3f (%.3f-%.3f)' % (np.median(b), *np.percentile(b, [2.5, 97.5])))
