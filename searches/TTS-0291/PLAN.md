# TTS-0291 Fragile pairs, step 2: do wide pairs run short at large separation? (frozen plan, 9 Dec 2026, before any model was compared with the DR4 counts)

Q-0132. Derek said yes to this step on 9 Dec 2026 (about 10:12 AM Pacific). Follows TTS-0286 (pilot, PR 765).
What was already seen before this plan: the pilot's DR4 pair counts per coarse bin (data/final_table.csv of TTS-0286). Nothing
was fitted to them and no disruption model existed. The sealed seed of the parked gravity test is never opened, and a pair's
speed difference is used only as a keep-or-drop cut (inside the finder), never tabulated against separation.

## Question
Are there fewer wide pairs of fast stars at large separation in Gaia DR4 than ordinary disruption (passing stars, the Galactic
tide) leaves? Extra disruption by compact dark objects would remove the widest pairs first. Result is either (a) a shortage,
which is a lead, never a discovery, or (b) an upper limit on the share of dark matter in compact objects of mass M.

## Data (all from TTS-0286, same finder and cuts, no new pair search)
- DR4 pair list `searches/TTS-0286/data/dr4_pairs.csv`, minus the pairs that have a flagged hidden partner
  (`dr4_hidden_partners.json`: either star flagged). Only DR4 is used. DR3 is not compared with DR4 (the pilot showed the jump is mostly
  smaller errors).
- Separation range 3,000 to 100,000 AU, six equal log bins (edges 3,000; 5,477; 10,000; 17,321; 30,000; 54,772; 100,000 AU).
  Below 3,000 AU the 3 arcsec rule cuts pairs (completeness 50% and falling); 1e5 to 2.06e5 AU is unusable (30% false pairs). Both are left out.
- False pairs: the pilot's shifted-sky counts per coarse bin (mean per sky, divided by 2), split between the two sub-bins by log width, subtracted;
  their Poisson uncertainty enters the bootstrap.
- Completeness: the pilot's planted-fake recovery per coarse bin (DR4: 73%, 72%, 70% for 3e3-1e4, 1e4-3e4, 3e4-1e5 AU), used for both
  sub-bins of a coarse bin, together with the hidden-partner survival fraction measured on the real pairs of that bin. The fakes were
  planted at random on qualifying stars, so this is the completeness for pairs on qualifying stars. Its Wilson range enters the bootstrap.
  Nuisance check: a log-linear tilt of completeness across the range of -15% to +15% (full range).

## Model (Monte Carlo, written in scripts/disrupt.py)
- Binaries start with a log-uniform semi-major axis a (300 to 1e6 AU), thermal eccentricity f(e)=2e, random orientation and phase, total mass
  1.2 Msun (2 x 0.6). Final projected separation is taken at a random orbital phase and orientation. Initial slope is imposed by reweighting:
  dN/da proportional to a^(-alpha), alpha free in [1.0, 2.2].
- Disruption over an age T by (1) passing stars (mass 0.5 Msun, number density from a time-averaged stellar mass density rho_star) and
  (2) when switched on, compact dark objects of mass M with number density f x rho_DM / M, relative speed from a Maxwellian
  (1-D dispersion 150 km/s). Impulse approximation for each encounter, Poisson number of encounters per impact-parameter bin, random orbital
  phase before each kick, energy and angular momentum followed with the real relative vectors; a pair is lost when its energy turns positive
  or its apocentre passes the Galactic tidal radius (1.7 pc x (Mtot/Msun)^(1/3)). Distant encounters beyond a split impact parameter are added
  as a Gaussian diffusion of the relative velocity. Approximation limits (impulse approximation fails for the tightest pairs; one fixed stellar
  environment) are reported.
- Fiducial: T = 10 Gyr, rho_star = 0.02 Msun/pc^3 (time-averaged along halo and thick-disc orbits), rho_DM = 0.008 Msun/pc^3, f = 0 for the null model.
  Nuisance scenarios, changed one at a time: T = 6 and 12 Gyr; rho_star = 0.005 and 0.05; rho_DM x 0.5; total mass 0.8 and 1.6 Msun.
- Dark-object masses M: 10, 30, 100, 300, 1000, 3000, 10000 Msun.
- Benchmark before use (not a pass mark for the data): with the disc-like density rho_star = 0.1 Msun/pc^3, T = 10 Gyr and no dark objects, the
  separation where half the pairs have survived should lie near 0.1 pc (about 2e4 AU, textbook value, Weinberg, Shapiro and Wasserman 1987;
  Bahcall, Hut and Tremaine 1985); and with no perturbers survival must be exactly 1. If the benchmark is off by more than a factor of 3
  it is reported and the limits are marked "model not benchmarked".

## Fit and test
Predicted count in bin i: N_i = A x C_i x I_i(alpha, scenario, M, f), with C_i completeness and I_i the Monte Carlo integral over the bin.
A and alpha are fitted (free), Poisson likelihood, to the six bin counts (counts are false-pair-subtracted and completeness-corrected
through the bootstrap; the bootstrap redraws counts, false pairs and completeness, 2,000 times).
1. Null model (stars + tide only, f = 0): Poisson deviance of the best fit, p-value by the bootstrap, 4 degrees of freedom. Also the
   fitted alpha and the fractional residual in the outer two bins.
2. Limit: for each M, profile likelihood in f with A and alpha refitted; the 95% one-sided upper limit on f is where the deviance rises
   by 2.71 over its minimum (and is quoted only where the null model fits). Quoted for the fiducial model and every nuisance scenario;
   the headline is the weakest (largest) limit across scenarios. Because alpha is free, the limit is conservative: any steepening that a
   single power law can absorb is not counted as disruption.
3. Lead rule: a "shortage" is called only if ALL of these hold: null-model p < 0.01; the deficit is in the outer bins (observed below model)
   and not in the inner ones; it survives every nuisance scenario and the completeness tilt; it appears in both age groups below if the
   age check was measured; and at least one dark-object model with f <= 1 gives a better fit than the null model by more than a deviance
   of 6.6. Otherwise no lead is claimed, and a poor null fit is reported as "the model or the initial slope does not describe the data",
   not as dark matter.

## Age check (second test, only if feasible)
Needs the proper motions of the pair stars, which the pilot did not keep. Fetched from the ESA archive, or if it is down the ESA bulk
Parquet files, the Heidelberg archive or any other copy of the same DR4 data (the source is named in the report). If none gives it, the age check is
reported as "unmeasured". Pair speed = mean of the two stars' sideways speeds. Two groups, fixed before looking: "older, halo-like" speed >= 200 km/s
and "younger, disc-like" 85 to 200 km/s. The same fit and limit are done in each group. Prediction written now: disruption by stars matters more for the disc-like
group; extra disruption from dark objects would appear in both. The speed is never tabulated against separation in the report beyond the
counts per bin in each group, and the pair speed difference is not used at all.

## Report rules
95% ranges on everything (bootstrap percentile for fitted quantities, exact Poisson for counts); say which parts are unmeasured; say
which data copy was used. No "discovered", no "validated". Results PR only. The run stays on this machine, not in Actions.
