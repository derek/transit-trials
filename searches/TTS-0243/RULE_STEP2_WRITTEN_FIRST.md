# TTS-0243 step 2 rule, written before any RUWE was read (8 Dec 2026)

Question: can Gaia DR4's RUWE (how badly a single-star position fit fails) separate star-sized impostors from real
giant planets among giant TESS candidates (Rp > 8 Earth radii) that have no Gaia orbit solution?

- Planets: giant TOIs with TFOPWG disposition KP or CP. Impostors: giant TOIs with disposition FP (most are eclipsing
  binaries), plus the 46 rows of step 1 whose Gaia minimum mass is over 80 Jupiter masses.
- Cutoff set from the planets only: the RUWE value below which 95% of KP/CP giants fall (so at most 5% of real planets
  are flagged). No impostor is looked at to place it.
- Report: share of impostors above the cutoff with 95% (Wilson) range, and the share of PC/APC candidates above it.
- Use: only ever a label that lowers a tier ("heavy-looking wobble") and only if impostors above the cutoff are at
  least 3 times as common as planets above it (95% ranges not overlapping). Otherwise: RUWE does not separate them,
  say so, and use nothing. A star with no RUWE is not measured, never a pass.
- Cross-match caveat: source picked as the one in 5 arcsec whose G is closest to the TESS magnitude.
