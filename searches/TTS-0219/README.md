# Jitter (EBLM J0629-67, TIC 167208380): Gaia's tilt for the third star's orbit sits about 2.7 degrees above the eclipse-timing model's, while period and loop size agree (hunch H-0182 held up)

**Result: refitting Gaia DR4's position measurements of Jitter from scratch (300 fresh resamplings) gives a tilt of
115.9 degrees (95% range 114.3 to 117.6) for the third star's orbit. The eclipse-timing model's own spread of answers
gives 113.3 (112.2 to 114.1). The difference is 2.7 degrees (95% range 0.8 to 4.7); only 0.2% of paired draws reach zero.
Period (903 days against 906 to 908) and loop size (0.98 against 0.88 to 1.04 milliarcseconds) agree. So the hunch's
test result happened: same period and size, tilt misses by more than the fit's resampling error. That makes three of
three triples (Carousel, Metronome, Jitter) with Gaia's tilt above the timing model's. Three is still too few to say the
timing models' tilts are biased, and the model's own sensitivity fits move its tilt by as much as the miss. Jitter's tier
does not change.**

Run 7 December 2026 (00:10 UTC, 4:10 PM Pacific on 6 December) by Claude (model `claude-opus-5-5`) for the project, as
the hourly slot-0 run testing hunch lead [H-0182](../../hunts/hunches/H-0182.md). It is a one-star hunch test, not a
sample search: no detection cutoff, no upside-down light-curve run and no planted fakes. The topic intro and this text
were written by hand (the Platform credit is at its limit until 1 January 2027). It reuses Gaia DR4 data saved by
[TTS-0183](../TTS-0183/) and the method of [TTS-0181](../TTS-0181/) to [TTS-0183](../TTS-0183/).

## What we looked for (topic intro)

- **What:** Jitter ([TTC-0004](../../cases/TTC-0004/)) is a pair of stars that eclipse each other every 18.3 days while a
  third star swings them round every 907 days. Our eclipse-timing models for two similar triples, Metronome and Carousel,
  got that outer orbit's period and size right but its tilt a little low next to Gaia's star positions.
- **Why:** If the timing models always get the tilt wrong in the same direction, something in how they are built is off.
  Jitter is the third and last triple with a Gaia orbit, so it is the check.
- **How:** refit Gaia's raw positions from scratch, resample them 300 times for an error range, and compare with the
  timing model's 2,000 saved answers and its sensitivity fits.

## The test, as written before (H-0182, added 5 Dec 2026)

> TEST: fit Jitter (TTC-0004, the third triple with a Gaia orbit) with searches/TTS-0181/scripts/s01_load.py and
> ops/gaia-dr4/scripts/bh_gb5.py and compare period, size and tilt with its timing orbit. HELD UP IF: period and size
> agree and the tilt misses by more than the fit's resampling error. Two out of three is still too few to say the timing
> tilts are biased; say so.

The hunch was written after Metronome (TTS-0182, 07:45 UTC on 5 Dec) and before Jitter's fit (TTS-0183, 08:40 UTC).
TTS-0183 ran the fit but did not record a verdict for the hunch; this run does, with a fresh resampling and a direct
comparison against the model's own spread.

How the words were read, fixed in `scripts/s06_tiltdiff.py` before the numbers were computed: "period and size agree" =
our 95% range overlaps the model's; "tilt misses by more than the fit's resampling error" = the 95% range of (our tilt
minus the model's tilt), pairing our 300 resampled fits with the model's 2,000 saved answers at random, does not include zero.

## What happened

1. **Data.** Gaia DR4's per-pass position measurements saved by TTS-0183
   (`searches/TTS-0183/data/dr4_epoch_astrometry_5283302527088185344.parquet`, from ESA's bulk files, Gaia DR4). No
   archive was queried this run. 69 of 92 passes have usable readings (`scripts/s01_load.py`).
2. **Fit from scratch** (`scripts/s06_tiltdiff.py`, fitter `ops/gaia-dr4/scripts/bh_gb5.py`, 20 random starts, CCD errors
   only): period 903.1 days, eccentricity 0.528, loop 0.982 milliarcseconds, tilt 115.95 degrees, chi-square 118 for 57
   degrees of freedom; the same numbers as TTS-0183.
3. **300 fresh resamplings** of the passes (seeds 3000-3299, not the 150 TTS-0183 used), each refit from scratch. Because
   whole passes are resampled, the spread reflects the real scatter, so the too-high chi-square does not shrink it
   (`data/tilt_test.json`):

   | | Our fit (95% range) | Eclipse-timing model (95% range of its 2,000 saved answers) | Agree? |
   |---|---|---|---|
   | period | 902.9 d (897.3 to 909.8) | 906.8 d (905.7 to 907.7) | yes, ranges overlap |
   | loop (half long axis) | 0.984 mas (0.955 to 1.032) | 0.88 to 1.04 mas (third star giving 3-8% of the light) | yes |
   | tilt | 115.86 deg (114.27 to 117.61) | 113.30 deg (112.17 to 114.11) | no, see below |

4. **Tilt difference** (our tilt minus the model's, 20,000 random pairs): **2.67 degrees, 95% range 0.77 to 4.68**; 0.2%
   of pairs at or below zero. In error units: 2.6 times the two spreads combined (ours 0.83, the model's 0.50 degrees).
5. **Against the model's sensitivity fits** (`cases/TTC-0004/orbit-model/data/variant_forecasts.csv`; each a single
   refit with one change): the difference stays above zero for all nine, from 2.1 degrees (0.5 to 3.8) with the second
   eclipses dropped to 6.0 degrees (4.4 to 7.7) with eclipse times only (that refit's tilt is 109.9). So the model's tilt
   moves by up to about 3 degrees depending on which eclipse data it uses: as much as the miss itself.

## Hunch follow-up

- **Lead:** [H-0182](../../hunts/hunches/H-0182.md), raised by [TTS-0182](../TTS-0182/) (Metronome and Carousel tilt).
- **Verdict: held up.** Period and loop size agree, and the tilt misses by more than our resampling error: the 95% range of
  the difference, 0.8 to 4.7 degrees, does not include zero (`data/tilt_test.json`). The miss is in the same direction
  as for Carousel (0.2 to 1.4 degrees) and Metronome (2.4).
- **What it does not show.** If each miss were equally likely to go either way, the third triple landing on the same
  side as the first two would happen one time in two by chance, so three triples are too few to say the timing models' tilts are biased. The timing model's own
  sensitivity fits move its tilt by up to 3 degrees, and the case page already says the pair's tilt is not trusted until
  a full light-curve model is built. Held up means the pattern continues, not that it is explained. The joint fit of
  eclipse timings and Gaia positions with the masses free (hunch lead [H-0183](../../hunts/hunches/H-0183.md), size
  large) is the test that could tell a model problem from chance.

## Hunch (not a finding)

Hunch: none this run (the next step is already lead H-0183).

## Data and limits

- Sources: Gaia DR4 EpochAstrometryGoldenSample rows saved in TTS-0183 (ESA bulk Parquet, read 5 Dec 2026); timing model
  answers from `cases/TTC-0004/orbit-model/data/` (`posterior_samples_thinned.csv`, `variant_forecasts.csv`); the model's
  loop range from `searches/TTS-0183/data/results.json`.
- The model's 2,000 saved answers cover its statistical spread only, not its sensitivity to which eclipses it uses
  (step 5). Our resampling covers the fit only, not any systematic error in Gaia's scan angles or times. The tilt mirror
  (64 against 116 degrees) is not an issue: both the model and Gaia put the orbit on the same side.
- One verdicts row (info, not a pass or fail), run `2026-12-07_tts0219-jitter-tilt-hunch-h0182_9a7cef`.
- Time: about 25 minutes, the fitting itself about 1 minute on 4 cores.

## Suggested test improvements

none
