# TTS-0241 rule, written before any epoch speed was read (8 Dec 2026)

Question: for the 25 stars in docs/gaia_dr4_wobble/dr4_planet_range_leads.csv, do Gaia's own speed measurements
(DR4 epoch radial velocities, RvsEpochParametersSingle, outlier_status 0) swing far more than a planet-mass companion
would make them swing at the astrometric period?

Method, fixed now: fit constant + 2 harmonics at Gaia's astrometric period (covers eccentric orbits); K_fit = half the
peak-to-peak of the fitted curve, error from 300 bootstrap resamples. K_planet = 2*pi*a1*sin i /(P*sqrt(1-e^2)) taken
from the Gaia orbit's own a0 (dark companion, sin i=1 = largest planet-like value).
Labels:
- "star-sized swing": K_fit - 3*sigma > max(1 km/s, 5*K_planet) -> the companion is far too heavy or bright for a planet
  of this mass: tier falls to Ruled out as a planet in this range (it is a binary).
- "flat": K_fit + 3*sigma < 1 km/s -> no star-sized swing; does NOT raise the tier (Gaia speeds are 0.3-1.5 km/s per
  epoch, 100x too coarse to see a planet's K of ~0.05-0.3 km/s).
- otherwise "unmeasured". Fewer than 8 usable epochs = unmeasured.
Never a pass for a missing value. Tier can only stay or go down ("when in doubt, downgrade").
