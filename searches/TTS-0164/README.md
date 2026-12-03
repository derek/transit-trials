# TTS-0164: Does Ember's result depend on how its light curve was cleaned?

**Result: yes, Ember holds.** The same 11.718-day dip, with the same depth, length and timing, appears in NASA's
light curve with no cleaning at all, with two other cleaning methods, and with DIPLO's. DIPLO's cleaning did not
shrink or distort it, and it did not flatter Ember's false-positive score either (1.1% on DIPLO's input, 0.6% on
a cleaner one). But that score depends strongly on which year of data the calculator is given: about 1% on the
2020-21 data the project's rule picks, 10 to 21% on the 2023 data. This recheck does not change Ember's tier; that
is the project lead's call.

**Update, 3 Dec 2026, 17:46 UTC:** the project lead moved Ember from Strong candidate to Vetted ("When in doubt,
downgrade. Always be pessimistic until all the data is convincing."). It returns to Strong only if a score that
uses all the data is convincing.

Ember is TIC 38699429, case [TTC-0007](../../cases/TTC-0007/). Run on 3 Dec 2026 by an AI helper
(claude-opus-5-5), at the project lead's request, after DIPLO's cleaning was found to have erased half of
Limbo's long dip (TTC-0039).

## Why check

A transit search first "cleans" a star's light curve: it removes slow brightness changes (spots, the spacecraft's
drift) so the short dips stand out. Cleaning can eat into a real dip if it follows the dip down. That happened on
Limbo, whose dip lasts 8 hours. Ember's dip lasts under 1.5 hours, the kind cleaning normally leaves alone, but the
toolkit's TRICERATOPS score and some of its fits used DIPLO-cleaned data, so it is worth checking directly.

## What was done

All inputs are NASA's own TESS-SPOC full-frame light curves (PDCSAP flux, the version NASA already corrects for
spacecraft effects and for light from neighbouring stars), 31 sectors from 2018 to 2023, 126,893 good points,
fetched through `lccache` on 3 Dec 2026 07:46 UTC. (Sectors 87-98, 2025, have no TESS-SPOC light curves; the
case's own photometry covers them.) Then four treatments of the same flux:

| Name | What it does to the light curve |
|---|---|
| **as-is** | Nothing. Each sector only divided by its median. |
| **straight line** | As-is, then each transit divided by a straight line through the data 1.7 to 7 hours either side of it. Nothing smooths across the dip. |
| **Gaussian process** | A flexible statistical model of the star's slow changes (celerite, Matérn-3/2, not allowed to bend faster than half a day), fitted to each sector with the transit times left out, then divided out. A different family of method from DIPLO's. |
| **DIPLO 0.5.0** | The toolkit's own cleaning (`transit.periodic.prep`): 15-minute bins, a half-day running median, transit times masked. What the toolkit's fits and TRICERATOPS saw. |

1. **Blind search** (box search, periods 1 to 40 days) on the as-is light curve and on a 1-day running-median
   cleaning (wotan, no transit mask), each also run on the same data turned upside down. The upside-down run
   shows how strong a signal pure noise produces here.
2. **Transit fit** (the same exposure-aware model as the case's own fit, `paper/scripts/tfit.py`; MCMC, 40 chains,
   8,000 steps, half discarded; longest autocorrelation 237 to 282 steps) on the straight-line, Gaussian-process
   and DIPLO versions.
3. **Odd/even check**: the depth of odd-numbered and even-numbered transits fitted separately (an eclipsing pair of
   stars often shows two unequal dips).
4. **Depth by season** (2018-19, 2020-21, 2023).
5. **TRICERATOPS**, the standard false-positive calculator, 20 runs on each of five inputs (see below).

Raw numbers: [`data/results.json`](data/results.json). Scripts: [`scripts/`](scripts/) (`recheck.py`, then
`tri.py`, then `figure.py`).

## Results

### The blind search finds Ember first, with or without cleaning

| Light curve | Strongest signal | Strength (SDE) | Strongest signal upside down |
|---|---|---|---|
| as-is (no cleaning) | 11.7184 d, 1.44 h | 31.3 | 7.7 (14.38 d) |
| 1-day running median | 11.7184 d, 1.44 h | 36.4 | 6.0 (8.98 d) |

With no cleaning at all, Ember's dip is still the strongest signal between 1 and 40 days, 4 to 6 times stronger
than the best thing noise makes in the same data. (A box search reports a box depth, 1.8 to 1.9% here, which is
always shallower than the fitted dip.)

### The fitted dip is the same under every cleaning

Medians with 68% ranges.

| Cleaning | Depth (k²) | Size if a planet | Period (days) | Dip length | Impact parameter | Star density from the dip |
|---|---|---|---|---|---|---|
| straight line | 2.39% (+0.23/−0.21) | 2.80 (2.67-2.93) Earth radii | 11.718153 ± 0.000012 | 1.46 h (1.39-1.54) | 0.34 (0.11-0.58) | 42 (29-53) g/cm³ |
| Gaussian process | 2.31% (+0.23/−0.20) | 2.75 (2.63-2.89) | 11.718155 ± 0.000012 | 1.43 h (1.37-1.50) | 0.32 (0.10-0.56) | 45 (32-55) |
| DIPLO 0.5.0 | 2.44% (+0.34/−0.26) | 2.83 (2.67-3.02) | 11.718170 ± 0.000015 | 1.45 h (1.36-1.58) | 0.45 (0.13-0.71) | 38 (21-56) |
| *case headline (own photometry, 2018-2025)* | *2.89%* | *3.07 ± 0.14* | *11.718161 ± 0.000006* | *1.43 h* | *0.23* | *50 (41-56)* |

- **Depth:** the three cleanings differ by 0.13 percentage points at most, smaller than each fit's own
  uncertainty (about 0.2). DIPLO's version is, if anything, the deepest, not the shallowest. So DIPLO's cleaning
  did not eat into Ember's dip.
- **Period and timing:** all agree within 1σ of each other and of the case's value.
- **Length and shape:** 1.43 to 1.46 hours everywhere; the dip's shape implies a star of 38 to 45 g/cm³, matching
  the star's measured 42 ± 4.
- **Why NASA's flux gives a shallower dip than the case headline (2.3-2.4% vs 2.9%):** that gap is the same in all
  three cleanings, so it comes from the photometry, not the cleaning. NASA's PDCSAP flux removes neighbouring
  stars' light using a catalogue estimate (it judged 19-47% of the light in its aperture to come from other
  stars, sector by sector); the case's own photometry fits each star separately. The case already quotes this as
  "2.2 to 3.0% depending on how neighbouring stars' light is removed". The sizes here, 2.75 to 2.83 Earth radii,
  sit inside its stated 2.7 to 3.1 range, toward the low end.

![Folded transit under three cleanings](figures/recheck.png)

*Grey: individual points; black: 15-minute averages; red: each fit's median model (drawn without the exposure
smearing used in the fit, and with generic limb darkening).*

### Odd and even transits match

| Cleaning | Odd transits | Even transits | Difference |
|---|---|---|---|
| straight line | 2.39 ± 0.10% (30 transits) | 2.28 ± 0.10% (29) | 0.7σ |
| Gaussian process | 2.32 ± 0.10% (31) | 2.21 ± 0.10% (29) | 0.7σ |
| DIPLO 0.5.0 | 2.37 ± 0.11% (31) | 2.37 ± 0.11% (29) | 0.0σ |

The case's earlier value was 0.6σ. Pass, under every cleaning.

### Depth by season

| Cleaning | 2018-19 (30-min exposures) | 2020-21 (10-min) | 2023 (200-s) |
|---|---|---|---|
| straight line | 2.32 ± 0.12% | 2.46 ± 0.12% | 2.20 ± 0.14% |
| Gaussian process | 2.23 ± 0.12% | 2.40 ± 0.12% | 2.12 ± 0.14% |
| DIPLO 0.5.0 | 2.31 ± 0.12% | 2.54 ± 0.14% | 2.26 ± 0.16% |

Steady over five years and three exposure lengths, within the noise.

### Against NASA's own detection (TESS-SPOC full-frame report, Sectors 56-69, Sept 2024)

NASA's own search ran on its own cleaned version of the 2023 data only (read from the report's XML on
27 Nov 2026, [`cases/TTC-0007/paper/data/tess_spoc_ffi_dv.json`](../../cases/TTC-0007/paper/data/tess_spoc_ffi_dv.json)).

| | NASA's report | This recheck |
|---|---|---|
| Period | 11.71868 ± 0.00018 d (fit), 11.71829 d (search) | 11.718153 to 11.718170 d (± 0.000012 to 0.000015) |
| Transit time near 2970.07 BTJD | 2970.0643 ± 0.0021 (fit), 2970.0709 (search) | 2970.0696 to 2970.0713 |
| Dip length | 1.51 ± 0.17 h | 1.43 to 1.46 h |
| Depth | 2.60 to 2.72% at fixed impact parameter 0.1-0.7; 3.17 ± 0.35% with it free (poorly pinned, 0.90 ± 0.47) | 2.31 to 2.44% (all data); 2.12 to 2.26% in the 2023 data NASA used |
| Odd/even | consistent (NASA's significance 0.99, where low would flag a difference) | 0.0 to 0.7σ |
| Flagged as eclipsing binary | no | — |

The period differs by 2.9 times NASA's own error bar. NASA's fit saw only about nine months of data (21 orbits),
while these fits span five years (about 160 orbits), so the small difference is expected from NASA's shorter baseline;
both line up on the same transit within 1 to 2 minutes at NASA's reference time. NASA's depth is about 1.3σ
deeper than this recheck's 2023 depth, within the noise, and depth there depends on the impact parameter, which
NASA's fit could not pin down.

### TRICERATOPS: DIPLO's cleaning didn't help Ember's score, but the score depends on which slice of data it sees

TRICERATOPS (version 1.1.0, through DIPLO 0.5.0, 20 runs per input, same settings as the 27 Nov score) takes the
data of one exposure length only. The toolkit's rule gives it the exposure length with the most points near
transit. Five inputs were scored on 3 Dec 2026; all use this recheck's own fit (period, timing, depth 2.31%).
Each number is the mean of 20 runs, with the range of those runs. It assumes the dip is real and a typical target.

| Input | Data | Points | Chance it is not a planet (FPP) | Nearby-star part (NFPP) |
|---|---|---|---|---|
| DIPLO's cleaning, 15-min averages (the 27 Nov setup) | 2020-21 | 714 | 1.11% (0.85-1.28%) | 0.52% (0.40-0.69%) |
| Gaussian-process cleaning, 15-min averages | 2020-21 | 723 | 0.62% (0.50-0.79%) | 0.22% (0.15-0.30%) |
| Gaussian-process cleaning, single 10-min exposures | 2020-21 | 1,079 | 1.13% (0.85-1.71%) | 0.45% (0.30-0.61%) |
| Gaussian-process cleaning, 15-min averages | 2023 | 554 | 10.0% (9.0-11.3%) | 5.3% (4.4-6.3%) |
| Gaussian-process cleaning, single 200-s exposures | 2023 | 2,400 | 21.3% (18.8-23.8%) | 11.1% (9.0-12.1%) |
| *27 Nov 2026, case page* | *2020-21* | *713* | *1.44% (1.05-1.73%)* | *0.53% (0.41-0.71%)* |

Raw numbers: `data/triceratops_<input>_20runs.json`. Gaia's list of nearby stars came from MAST's copy of Gaia DR3
for the first three rows and the 2023 single exposures (ESA's archive refused with "queue full" and Heidelberg's
copy did not answer), and from ESA's archive for the other two once it was back; the two sources give the same
answer for the 2020-21 data (1.11% and 1.13%), so the copy is not what moves the score.

What this shows:
- **DIPLO's cleaning did not flatter Ember.** On the same 2020-21 data, the light curve DIPLO never touched scores
  lower (0.6%) or the same (1.1%) as DIPLO's (1.1%). The 27 Nov score reproduces (1.44% then, 1.11% now; the
  small drop fits the slightly shallower depth used now, 2.31% instead of 2.45%).
- **Which year of data TRICERATOPS sees matters far more than the cleaning.** The 2023 data give 10% when averaged
  to 15 minutes and 21% as single 200-second exposures; the 2020-21 data give about 1% either way. Two things
  likely contribute: the 2023 data have fewer averaged points (554 against 723) at the same noise, and the dip
  measured in 2023 alone is a little shallower (2.12-2.26%, against 2.40-2.54% in 2020-21, within about 1.5σ).
  Single 200-s points are each noisier (2.7%) than the dip is deep. This is not settled: it is one star.
- The project's rule (the exposure length with the most points near transit, fixed before Ember was scored)
  picks the 2020-21 data, and under it Ember stays under the 1.5% line. But a different reasonable slice of the
  same star puts it well above. That is a weakness of feeding TRICERATOPS one slice, worth fixing in DIPLO (see
  below). On this result the project lead moved Ember to Vetted (3 Dec 2026).

## What this does and does not show

- It shows that Ember's dip is in NASA's own light curve before any cleaning, and that four very different
  treatments (none, a straight line, a statistical model, DIPLO's running median) give the same period, length,
  shape and, within the noise, the same depth. DIPLO's processing did not introduce an error here.
- It does not test the photometry itself: all four start from NASA's PDCSAP flux. The case's own star-by-star
  photometry gave a deeper dip (2.9%); the difference comes from how neighbouring stars' light is removed and is
  already shown on the case page as a range. MIT's QLP light curves, the usual second pipeline, don't exist for
  this star (QLP stops at brighter stars; `lccache` found none in any sector).
- Limbo's problem was specific to long dips: a half-day running median follows an 8-hour dip down. For a 1.4-hour
  dip the same window is 8 times longer than the dip, and with the transit masked, as the vetting step does, it
  barely moves. This recheck is one star; it is not a check of DIPLO's cleaning in general.

## Side finding for DIPLO (not used here, does not affect Ember)

`transit.fit.texp_of_sector` (DIPLO 0.5.0 and current main) gives sectors 14 to 26 a 10-minute exposure. TESS
full-frame images in sectors 14 to 26 (the first northern year) were 30-minute exposures, like sectors 1 to 13;
10 minutes started in sector 27. The fit and TRICERATOPS inputs therefore under-model exposure smearing for
northern stars observed in 2019-20. Ember has no data in sectors 14 to 26, so it is unaffected. This recheck reads
each sector's exposure from its own file header (`TIMEDEL`) instead.

## Suggested test improvements

- Give TRICERATOPS more than one slice of data, or score each exposure length (and each year) separately and
  report the spread, so a candidate's score doesn't hinge on which slice the rule picks (Ember: 0.6% to 21%).
  This changes how candidates are judged, so it would be a DIPLO release with the deep scorecard.
- Read each sector's exposure time from the light-curve header instead of a sector-number rule (above).
- When a case's depth is quoted from one cleaning, record the depth under a second, unrelated cleaning beside it;
  for Ember it took about 15 minutes of computing.
