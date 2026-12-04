# TTS-0171 stacking check: written 4 Dec 2026 before any stacked number was computed

**Question.** Individually the answer-key planets are too faint in Gaia DR4 to see in colour. Stacked, does the average blue (BP)
depth differ from the red (RP) depth, and does that differ between the known planets (87) and the known false alarms (69)?
Development half of the answer key only (same 156 stars as `data/stars.csv`; the locked half is not opened).

**Per star, per band (BP, RP).** Fold the Gaia epochs on the TOI ephemeris (P, t0 from the answer key; Gaia time + 2455197.5 - 2457000 = BTJD).
In-transit = |phase| < T14/2. Epochs further than 5 robust sigma from the median are dropped OUTSIDE the transit only.
d = 1 - mean(in)/mean(out); sigma_d = robust scatter / sqrt(n_in) / (out-of-transit mean). Needs n_in >= 1 in BOTH bands, else the star is left out and counted.
f = d / d_exp, sigma_f = sigma_d / d_exp, with d_exp the depth in `stars.csv` (from the TOI planet radius).

**Stack per group.** Common weight per star w = 1 / (sigma_f_BP^2 + sigma_f_RP^2). F_b = sum(w f_b) / sum(w). Colour ratio R = F_BP / F_RP.
- Error on F_b and R: 2,000 bootstrap resamples of the stars. Noise level: 1,000 stacks with a random phase shift per star (transit kept out of the window).
- **Detected** only if F_RP is at least 3 x the random-phase scatter of F_RP. If a group's stack is not detected, its R is *unmeasured*, not a result.
- Planet stack is *consistent with colourless* if |R - 1| < 2 sigma_R. Planets and false alarms *differ* if |R_fp - R_planet| > 2 sqrt(sigma_R_fp^2 + sigma_R_planet^2).
- Reported either way, with the number of stars used and the weight share of the 5 heaviest stars (if one star holds over half the weight, the stack is that star).
