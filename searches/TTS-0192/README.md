# TTS-0192: TESS check of Gaia's five long-period transit candidates on no NASA list (ledger line B28e, hunch lead H-184008)

**Result: the hunch did not hold up (0 of 5 stars show repeating dips at a shorter period), and none of the five is a candidate.**
Three of the five show one lone dip each that is not seen again at Gaia's period. One star, TIC 99146025 (Gaia-TROI-01004), has a
strong, regular 3.0154-day dip that is not Gaia's 28.09 days; it is far too large for a planet (about 2.2 Jupiter radii) and is
ruled out as a planet candidate. It is in no TOI, CTOI, SPOC TCE or eclipsing-pair list we checked, so it is a lead for a possible
eclipsing pair, not a find. The measurement is weak for the other four: the planted fake dip was found in 0 of 5 stars.

## The idea in plain words
Gaia's space telescope lists about 1,000 stars that dim regularly. Five clean ones with periods of 20 to 53 days are on no NASA or
TESS list. Gaia saw each star only about 60 times, unevenly, so a period like 28 days could really be a multiple of the true one
(for example 14 or 5.6 days). The scouting thread guessed this. We look in TESS light curves for dips at Gaia's period and at
Gaia's period divided by 2 to 6.

## Rule written before any result (not changed afterwards)
A star "dips at a shorter period" if, at Gaia's period divided by k (k = 2 to 6), the best box fold (width = Gaia's duration) in the
real light curve has signal-to-noise of at least 5 and is higher than the highest upside-down fold at any of the six periods
(k = 1 to 6) of the same star. "Dips at Gaia's own period" is the same rule at k = 1. HELD UP IF at least 3 of the 5 stars dip at a
shorter period and none dips at Gaia's own. Otherwise it did not hold up.

## What was done (`scripts/`, `data/`)
1. Matched each Gaia position to the TESS Input Catalog (MAST, 15 arcsec, Gaia G within 0.5 mag): 5 of 5 matched, one star each
   (`data/sample.csv`); 4 to 6 TESS sectors each. Light curves via the cache: NASA 2-minute (SPOC) for TIC 329602120 and 424431647,
   MIT QLP for the other three.
2. DIPLO 0.5.0 periodic search (frozen `periodic_gates_v8` cuts, nothing changed), 2.5 to 56 days, real, upside down, and with one
   planted fake (3,000 ppm, 4 h, 9.3 d). A fake counts as found if a coherent peak within 2% of 9.3 d beats the frozen bar (SDE 14.86).
3. Direct fold (`scripts/s03_fold.py`) at Gaia's period and at 1/2 to 1/6 of it, real and upside down (`data/fold.csv`).
4. Per-event view (`scripts/s04_events.py`, `data/events.csv`): each cycle that covers the best phase, and what the single events
   look like (`scripts/s06_look.py`).
5. Cross-match against TOI, CTOI, SPOC TCE, the TESS eclipsing-binary catalogue, TESS Ten Thousand, SuperWASP and VSX
   (`scripts/s05_catalogues.py`, `data/catalogues.csv`).
6. For the one star with a strong regular dip: odd/even and secondary (`scripts/s07_eb_check.py`), the frozen periodic gates and the
   deep tests without TRICERATOPS (`scripts/s08_gates_deep.py`, `data/deep_99146025.json`).

## What we found (`data/numbers.json`, `data/fold.csv`, `data/events.csv`)
| Gaia candidate (TIC) | Gaia period | TESS sectors | Real fold S/N at Gaia's period (k=1) | Best real S/N at k=2-6 | Upside-down max S/N | Rule: own period / shorter period |
| --- | --- | --- | --- | --- | --- | --- |
| 00929 (287764939) | 20.8 d | 5 (QLP) | 3.2 | 3.3 | 3.3 | no / no |
| 01293 (268814143) | 23.2 d | 5 (QLP) | 3.9 | 6.2 | 6.2 | no / no (6.15 is not above the upside-down 6.20) |
| 01260 (329602120) | 52.7 d | 5 (SPOC) | 7.8 | 7.5 | 3.3 | yes / yes, one dip, 0.12 d from a gap in the data |
| 01084 (424431647) | 26.4 d | 4 (SPOC) | 8.9 | 8.8 | 4.1 | yes / yes, one dip |
| 01004 (99146025) | 28.1 d | 6 (QLP) | 12.3 | 2.3 | 8.7 | yes / no, see below |

- **The rule's "yes" answers are single events, not repeating dips.** In `data/events.csv` each of the three has exactly one cycle
  with a dip (01260 at BTJD 2346, 01084 at 2406.7, 01004 at 3688.0) and the other covered cycles at the same phase are flat. A fold
  with a free phase always matches one lone dip, and it matches again at 1/2, 1/3 and so on, because the same dip falls on those
  folds. So the rule reports them, but they do not show a period at all. 01260's dip sits at the edge of a data gap (a likely
  systematic). 01084's is one 6-hour stretch about 2,700 ppm low. Both stay unconfirmed signals at most and are not followed up (when
  in doubt, not a lead).
- **Verdict on the hunch: 0 of 5 stars dip at a shorter period in the sense the hunch needs** (a repeating dip at P/k); by the
  written rule 2 of 5 do, but only because of the single events above, and 3 of 5 also dip at Gaia's own period, so it fails the
  "none at Gaia's own" half. Either way it did not hold up. 95% range for 0 of 5: 0-43%.
- **Gaia-TROI-01004 (TIC 99146025) is a different, real signal.** The DIPLO search finds a coherent dip at **3.0154 days**, SDE
  27.4 against the frozen bar 14.86 (upside-down copy 6.9), 24 dips over 6 sectors, 2.1% deep and about 3 hours long. Odd and even
  dips agree (21,019 and 21,441 ppm, 0.6 sigma apart), no secondary dip (625 +- 370 ppm). 28.09 d / 3.0154 d is 9.3, not a whole
  number, so Gaia's period is not a clean multiple of it either. Frozen periodic gates (v8): every gate passes except **G3_size
  (24.9 Earth radii against a limit of 8)**, i.e. a body of about 2.2 Jupiter radii. The deep tests agree: the fit rules a small
  body out (large-k delta-chi2 60), LEO-Vetter flags a false positive (FP=True, FA=False), and the held-out halves both show the dip
  (S/N 37). Pixel tests and the Gaia flags that need a Gaia match were **not measured** (the Heidelberg Gaia copy answered HTTP 400 for
  this star); another copy of the same release (ESA, `data/gaia_esa_99146025.txt`) gave RUWE 0.94 and no non-single-star flag,
  so no sign of a close companion in Gaia. **TRICERATOPS was not run (about 70 minutes, outside the time box): unmeasured, not a pass.**
  Verdict: **Ruled out** as a planet candidate (too large, LEO-Vetter flag). It may be an unlisted eclipsing pair seen only in
  30-minute full-frame data; that is a lead for someone to look at, nothing more.
- **How well this could see a dip: poorly.** The planted fake (3,000 ppm, 4 h, 9.3 d) was found in 0 of 5 stars (95% range 0-43%;
  best coherent SDE near 9.3 d was 11.5, below the bar of 14.86). So "no repeating dip at P/k" is a weak negative, not a
  clean one; the sectors are few and the QLP stars are noisy.
- Catalogues: none of the five is a TOI, CTOI, SPOC TCE, in the TESS eclipsing-binary catalogue, TESS Ten Thousand or SuperWASP.
  VSX lists only rotators and one RS CVn at 55 to 110 arcsec, outside TESS's pixel.

## Hunch
Hunch: Gaia-TROI-01004's 3.0154-day dip has the right depth and duration to be the same dip Gaia saw (Gaia: depth 29 ppt, 12 dips,
duration 4 h; TESS: 21 ppt, 24 dips, about 3 h) at a period Gaia got wrong by a factor 9.3. TEST: fold the Gaia-TROI-01004 TESS data
at 3.0154 d and compare depth and duration with Gaia's table, and check whether Gaia's 12 in-transit points could fit a 3.0154 d
ephemeris (needs Gaia's per-pass times). HELD UP IF Gaia's dip times are consistent with the 3.0154 d ephemeris at Gaia's epoch.
(Not tested here; the Gaia pass times are not in our scout list.)

## Suggested test improvements
none. (The free-phase fold treats one lone dip as a match at every period; the scout thread's own B28 lines should say "at least two
separate dips" when they ask for a period test. This is one run, not a recurring weakness.)

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`); TIC via MAST; light curves via the cache (NASA SPOC, MIT QLP); lists for the
cross-match fetched 5 Dec 2026 (`data/catalogue_fetched.json`); VSX via VizieR mirror 'Harvard'. Gaia DR3 flags for TIC 99146025: Heidelberg TAP
returned HTTP 400, ESA TAP answered. No verdicts-table rows were written. The write-up was drafted by hand, not by Haiku.
