# TTS-0292: Q-0055, Gaia DR4 epoch photometry as a second date for Solo's single dip

**Result: prediction met (mostly unmeasured). Gaia's 96 brightness readings of Solo (TIC 193980106, TTC-0012) can rule out only about
13% of the 118-166 day period range, as thin slivers, and say nothing about the other 87%.** No period is confirmed and no verdict changes:
Solo stays a single-transit candidate. No message to Derek is needed.

## Idea and prediction (written before the run)
Idea: Solo dimmed once (0.68%, 8.8 h, 22 Sep 2024). If it is a planet on a 118-166 day orbit, Gaia's DR4 epoch photometry (about 96 readings,
2014-2017, about 3,000 ppm scatter each) may have caught it mid-dip on some date. Prediction: only dips over ~0.5% show, so most leads are
unmeasured and at most one or two have usable coverage. Unmeasured = no Gaia reading falls inside the predicted dip window.

## Rule fixed before looking
For each trial period (118.45-166.1 d, step 0.01 d) predict the dip from the TESS time (BTJD 3575.8465) and count Gaia readings inside the
central 90% of the 8.8 h dip. No reading inside = **not measured**. Readings inside whose mean flux is not below -0.34% (half the depth) =
**period excluded**. Otherwise **still allowed**.

## What was done
Source: ESA DataLink `EPOCH_PHOTOMETRY` for Gaia DR4 2083119714778755840 (answered, no other copy needed; `data/solo_epoch.xml`, fetched
2026-12-09). Script `scripts/s1_solo_gaia_dates.py`, output `data/solo_gaia_dates.json` (all numbers below). DIPLO not used (no search or gate):
newest official DIPLO 0.17.2 only for the install check.
- 96 readings (BTJD -34 to 1857), scatter 2,977 ppm (robust), 4,765 trial periods.
- **Not measured: 4,079 periods (86%)**: no Gaia reading falls in the dip.
- Measured: 686 periods; **608 excluded, 78 still allowed**. Excluded periods total about 6.1 of 47.6 days (13%), scattered as 1-3 hundredth-day slivers
  (for example 118.67, 118.84-118.89, 119.46...), not a clean gap.
- **Planted-fake check** (same rule, 0.68% dip planted on the real readings at 2,000 random periods; 281 had a reading in the dip): the rule saw
  the dip in 250 of 281 (89%, 95% range 85-92%). So about 1 in 9 truly dipped periods would be wrongly excluded.
- Known answer: Encore (TIC 144818726, TTS-0229) already used this idea (two Gaia points 1% low 17 cycles earlier). Not re-run here.

## Meaning
Gaia's scatter (3,000 ppm) is close to half the dip, so each exclusion is a modest-strength statement and the coverage is thin. The Solo period
estimate (about 131 d, 118-166 d) is unchanged in practice. Other single-dip leads: only Encore is a case; TIC 66692069 (two eclipses 743.6 d apart)
needs its two event times first (not in the files read), and CTOI leads are Q-0113. A third Gaia date would be more useful for them than for Solo.

## Hunch
Hunch: none this run.

## Suggested test improvements
None.
