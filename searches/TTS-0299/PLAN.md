# TTS-0299 Fragile pairs, step 3: do slow nearby disc pairs share the steepening? (frozen plan, 9 Dec 2026, before any slow-star pair was found)

Q-0135. Derek chose the lean step 3 on a decision card on 9 Dec 2026 (3:52 PM Pacific). Follows TTS-0286 (pilot) and
TTS-0291 (step 2, PR 771). Lean = no per-visit position refit.

## What step 2 left open
The 6-step DR4 separation counts of fast stars (v_tan over 85 km/s, closer than 700 pc) fall off faster at 5e4 to 1e5 AU than one starting
slope broken up by stars and the tide predicts. Two readings fit equally well: (H_init) pairs START with a steeper slope beyond about
2e4 AU, ordinary stars only (deviance 3, four free numbers); (H_DM) one starting slope plus compact dark objects of 100 Msun or more as
10% to 30% of the dark matter. What was seen before this plan: only the fast sample. No slow-star pair has been looked at.

## New sample (slow nearby disc stars), same finder
- DR4 stars closer than 200 pc (parallax over 5 mas), parallax_over_error > 5, sideways speed v_tan <= 85 km/s (so the sample does not
  overlap the fast one), same main-sequence line, same pair cuts as TTS-0286 (3 arcsec, 3 sigma parallax, Delta-mu rule with sigma_Delta-mu
  <= 0.12 mas/yr, triples dropped), same six log bins 3,000 to 100,000 AU. Code: TTS-0286's finder.py with the speed cut reversed.
- Shifted-sky control (four 1 degree offsets), planted fakes (20,000, same recipe, sep 3e3 to 1e5 AU, 5 Msun orbital speed), hidden-partner drop
  (RUWE > 1.4, Gaia non-single-star solutions, RV scatter), all as in TTS-0286. The slow stars have more chance alignments; a bin counts only if
  false pairs are under 20% of its pairs, else it is dropped from the fit and reported.
- A pair's speed difference is used only as the keep-or-drop cut inside the finder, never tabulated against separation. The sealed seed of the parked
  gravity test is not opened. (The slow nearby sample overlaps the parked gravity test's volume; no gravity quantity is computed.)
- Data: ESA Gaia archive TAP, else the bulk Parquet files, else Heidelberg (named in the report).

## Model (same code as TTS-0291, scripts/disrupt.py copied)
Fast sample environment: rho_star = 0.02 Msun/pc^3, T = 10 Gyr (fiducial). Slow disc sample environment: rho_star = 0.1 Msun/pc^3,
T = 5 Gyr (younger disc; nuisance T = 3 and 8 Gyr and rho_star 0.05 and 0.2 one at a time). Dark objects (M = 1,000 Msun, the rate is the same for
all M of 100 Msun and above) with f a share of rho_DM = 0.008 Msun/pc^3, the same in both samples.

## Joint fit (both samples at once, 12 bin counts, free amplitude per sample)
Completeness per bin for each sample from its own planted fakes (and hidden survival), false pairs from its control, as in step 2.
- H_init: one shared initial broken power law (alpha1, alpha2, a_break in [1e4, 5e4] AU), f = 0. 5 free numbers.
- H_DM: one shared single power law alpha, f free. 4 free numbers.
- Reference: H_both (broken slope and f), only to show whether adding dark objects helps once the break is shared.
- Also each sample alone with the single-slope stars-only model (does the slow sample show a deficit at all).
Poisson deviance; 95% ranges by bootstrap (nuisance redrawn, 400 draws).

## Decision rules, fixed now
1. If the slow sample alone (stars only, single slope, T = 5 Gyr, rho_star = 0.1) fits (bootstrap p >= 0.05), then disruption by stars alone
   already explains the slow pairs and the fast-sample deficit needs something else: reported, no claim.
2. H_init is preferred if deviance(H_DM) - deviance(H_init) > 10 and H_init fits both samples (p >= 0.01).
   H_DM is preferred if deviance(H_init) - deviance(H_DM) > 10 and H_DM fits both samples (p >= 0.01). Otherwise "undecided".
   Preferring H_DM over H_init is a LEAD for a dark-object shortage only if it also holds at rho_star = 0.05 and 0.2 and T = 3 and 8 Gyr for the slow
   sample; never a discovery. Preferring H_init means no limit can be drawn from step 2 and the shape is a property of how pairs form.
3. If neither fits both samples, report that the shared-shape idea fails and say what moved; no limit.
4. A limit on f is quoted only if a joint model that fits both samples (p >= 0.01) is available, with its 95% upper edge across the scenarios.
Prediction written now: H_init fits both samples and is preferred or undecided; no dark-object lead.

## Unmeasured, said in advance
Per-visit position refit of the widest pairs; comparison with published limits; real ages of the pairs.
