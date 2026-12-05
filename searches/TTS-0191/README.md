# TTS-0191: the six brightest ultra-short-period Gaia transit candidates on no NASA list, checked in TESS (ledger line B28d, hunch lead H-184007)

**Result: no dip at Gaia's period in any of the six stars, no eclipsing-pair signature, and no candidate.** At Gaia's period
(0.54 to 0.79 days) and at half, one and a half and twice it, the best signal-to-noise is at most 3.8 in the real light curve, the
same level as the upside-down control. None of the six is in the TESS eclipsing-binary catalogues, so the guess that these are
half-period eclipsing pairs is not supported either: there is nothing there to fold.

## The idea in plain words
Gaia's space telescope lists about 1,000 stars that dim regularly, like a planet crossing the star. About 17% of the clean ones have
periods under one day, far more than real planets that close should give, so the scouting thread (`ops/astrobot/dr4_scout/`) guessed
many are really eclipsing pairs seen at half their true period. For a pair at twice Gaia's period, the two dips differ (one eclipse
deeper than the other) or a second, shallower dip shows between them. This run takes the six brightest such stars (set
`ultrashort6`) and looks for exactly that.

## What was done (`scripts/`, `data/`)
1. Matched each Gaia position to the TESS Input Catalog (MAST, 15 arcsec, Gaia G within 0.5 mag): 6 of 6 matched, one star each
   (`data/sample.csv`). Observed in 2 to 7 TESS sectors each.
2. Light curves via the cache: NASA 2-minute (SPOC) for five; MIT QLP for TIC 30423243 (Gaia-TROI-00945, noisy).
3. DIPLO 0.5.0 periodic search (frozen `periodic_gates_v8` cuts, nothing changed), 0.25 to 4 days, real, upside down, and with one
   planted fake (2,000 ppm, 1 h, 0.67 d). A fake counts as found if a peak within 2% of 0.67 d beats the coherent bar (SDE 14.86).
4. A direct fold (`scripts/s03_fold.py`) at Gaia's period and 1/2, 3/2 and 2 times it, using Gaia's duration: best-phase depth and
   signal-to-noise, real and upside down. At Gaia's period also the odd-numbered against even-numbered cycles at the best phase, and
   the depth half a cycle away (a secondary).
5. Cross-match by TIC and position against TOI, CTOI, SPOC TCE, the TESS eclipsing-binary catalogue, TESS Ten Thousand, SuperWASP and
   VSX within 120 arcsec (`scripts/s05_catalogues.py`, `data/catalogues40.csv`; lists fetched 5 Dec 2026).

## What we found (`data/fold.csv`, `data/oddeven.csv`, `data/search.jsonl`, `data/numbers.json`, `data/catalogues40.csv`)
| Gaia candidate (TIC) | Gaia period | Curve | Best fold signal-to-noise at Gaia's period, real / upside down | Best of the 4 periods, real / upside down | Odd vs even depth (sigma) | Secondary (sigma) | 3-sigma depth limit | Fake found |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 00945 (30423243) | 0.539 d | QLP | 3.8 / 2.1 | 3.8 / 2.2 | 0.3 | -0.1 | ~340 ppm | yes (SDE 20.2) |
| 00991 (58826856) | 0.572 d | SPOC | 2.2 / 2.5 | 2.9 / 2.7 | 2.1 | 0.0 | ~150 ppm | yes (78) |
| 01027 (269907361) | 0.579 d | SPOC | 3.0 / 2.7 | 3.1 / 2.9 | 0.6 | -0.5 | ~330 ppm | yes (22) |
| 01021 (73093510) | 0.794 d | SPOC | 2.8 / 1.8 | 3.5 / 2.1 | -2.0 | 0.8 | ~280 ppm | yes (35) |
| 01047 (141266649) | 0.629 d | SPOC | 2.3 / 1.5 | 3.3 / 2.5 | -1.7 | -0.4 | ~205 ppm | yes (44) |
| 01045 (92025383) | 0.611 d | SPOC | 1.3 / 3.3 | 1.9 / 4.9 | -0.1 | -0.9 | ~1,000 ppm | **no** |

- Nothing reaches 4 at Gaia's period. The odd-versus-even differences (largest 2.1 sigma, for a fold with signal-to-noise 2.2) are
  what noise gives when the best phase is picked; with no dip to compare they carry no weight.
- **Gaia-TROI-01045 is a different kind of star.** Its real search peaks are very strong (SDE 36.8 at 1.494 d, depth ~7,900 ppm),
  but a plain periodogram puts the real period at 0.187 d (4.5 hours; `scripts/s06_ls.py`), with swings of about 0.6%. That is a
  fast pulsating star (or contact pair) and not at Gaia's period; it is in no eclipsing-binary list or VSX within 120 arcsec. Its
  scatter (3,300 ppm) hides any dip near Gaia's 0.61 d and the planted fake was lost, so it is a weak measurement. Not followed up
  (when in doubt, not a lead).
- The other VSX entries (TIC 269907361: a Gaia-classified RS CVn and two pulsators 42 to 111 arcsec away; TIC 73093510: an RS CVn and
  an eclipsing star 0.254 d at 118 arcsec) are different stars well outside TESS's pixel; none is at the target's position.
- No odd/even, pixel, literature or TRICERATOPS step was run on a signal, because there is no signal to vet.

## Hunch follow-up
Tests lead **H-184007** (the Gaia DR4 scouting thread's hunch: many ultra-short Gaia transit periods are half the period of an
eclipsing pair). The lead's HELD UP IF was "at least 3 of the 6 show different odd and even depths or a secondary at twice the
period". **Verdict: did not hold up.** 0 of 6 show a secondary (all within 1 sigma of zero) and 0 of 6 differ odd to even by 3
sigma (largest 2.1, in a fold with no dip); none is a known eclipsing pair. 0 of 6 is under 39% (95% Wilson range 0-39%), so six
stars cannot rule the idea out for the other 30 or so sub-day Gaia periods. Five of the six are well measured (planted fake
found in 5 of 6, 95% range 44-97%); the sixth (01045) is weak, so counting it out leaves the verdict the same (0 of 5).

## Hunch
Hunch: none this run (the six stars show nothing that suggests a new idea; Gaia-TROI-01045's 4.5-hour variation is an ordinary
variable-star case).

## Suggested test improvements
none.

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP, 5 Dec 2026); TIC via MAST (answered, ~3 min); light curves via
the cache (NASA SPOC, MIT QLP); lists for the cross-match fetched 5 Dec 2026 (`data/catalogue_fetched40.json`); VSX via VizieR
mirror 'Harvard' as named in `data/catalogues40.csv`. No outage; no mirror was needed for any step. No verdicts-table rows were
written (as for TTS-0186 to 0188). The write-up was drafted by hand, not by Haiku.
