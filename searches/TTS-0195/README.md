# TTS-0195: TESS check of the ten brightest Gaia transit candidates that Gaia's own review rejected (ledger line B28h)

**Result: no planet candidate. Gaia's reviewers were right to reject these stars: 5 of the 10 are eclipsing pairs of stars
that dip at Gaia's period, 4 of those 5 already in eclipsing-pair lists.** Six of the ten stars show a dip at Gaia's period
or a simple fraction of it (60%, 95% range 31-83%). Five of the six are deep (1% to 5%) and have the signs of two stars
eclipsing each other. The sixth, Gaia-TROI-00937 (TIC 344947332), is a 0.9% dip seen twice in one TESS sector and not
again in later sectors: an **unconfirmed signal**, nothing more. Four stars show no dip at Gaia's period (one of them, a known eclipsing pair, has
its strong signal at a different period; three more have unrelated strong signals, see below). The hunch H-184009 (that the rejections agree with TESS) held for the reason it
should: the dips that exist are pairs of stars, not planets.

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim like a planet crossing the star (`vari_planetary_transit`). 468 are
on no TOI, CTOI or NASA list; Gaia's own reviewers marked 71 of those REJECTED. This run takes the 10 brightest of the 71
(G 9.0 to 11.5; the list is `data/shortlist.csv`, from `ops/astrobot/dr4_scout/gaia_troi_not_on_nasa_toi_lists.csv`).
If a rejection was too strict, TESS, which watches the same stars for weeks, should show a clean dip at Gaia's period
with no sign of two stars (equal odd and even dips, no second dip halfway).

## What was done (`scripts/`, `data/`)
1. TIC match by position (MAST, 15 arcsec, Gaia G within 0.5 mag): 10 of 10 matched (`data/sample.csv`).
2. Light curves via the shared cache: NASA 2-minute (SPOC) for all ten. DIPLO 0.6.0 periodic search (frozen
   `periodic_gates_v8` cuts, nothing changed), 0.4-15 d, **real and upside down**, plus **one planted fake** per star
   (2,000 ppm, 2.5 h, 3.3 d) (`scripts/s02_search.py`, `data/search.jsonl`).
3. A direct fold at Gaia's period times 1/3, 1/2, 2/3, 1, 3/2, 2, 3 with Gaia's duration, best phase, real and upside down
   (`scripts/s03_fold.py`, `data/fold.csv`, summary `data/numbers.json`).
4. For the six stars that dip: period refined, box width chosen from five, odd/even depths, depth at phase 0.5, real and
   upside down (`scripts/s05_eb.py`, `data/eb_checks.json`).
5. Known-pair lists for all ten: TESS Ten Thousand, SuperWASP false-positive list, Prsa+2022 TESS eclipsing-binary
   catalogue, VSX (VizieR Harvard copy; `scripts/s06_lists.py`, `data/lists.txt`).
6. Gaia-TROI-00937: SPOC covers only one 26-day stretch, so MIT QLP curves for the other sectors were added
   (`scripts/s08_00937.py`, `data/s08_00937.json`).

## What we found
| Star (TIC) | Gaia period, G | Dip at Gaia's period (real / upside-down fold S/N) | Depth | Odd vs even (ppm) | Second dip at phase 0.5 | Known lists | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01046 (138906428) | 2.454 d, 11.0 | 118.5 / 5.6 | 1.3% | 11,979 vs 13,539 (14 sigma) | none | VSX EA 2.4538 d, SuperWASP EBLM/SB1 | eclipsing pair, ruled out |
| 00870 (26971442) | 3.280 d, 11.1 | 203 / 4.1 | 0.96% | 9,508 vs 9,619 (1.6 sigma) | none | VSX EA 3.2795 d | known eclipsing pair, ruled out |
| 00907 (244352837) | 4.205 d, 11.2 | 219 / 5.0 | 5.3% | 51,845 vs 53,841 (4.2 sigma) | 1,434 +- 561 ppm | none (VSX, Prsa, T10K, SuperWASP all empty) | **unlisted eclipsing pair**, ruled out as a planet |
| 01161 (193271278) | 6.523 d, 10.7 | 49 at Gaia, 151 at Gaia/3 (2.174 d) / 4.5 | 1.1% | 11,492 vs 10,472 (17 sigma) | 373 +- 121 ppm | VSX EA 2.1743 d, Prsa TESS EB 2.1743 d | known eclipsing pair at a third of Gaia's period |
| 01114 (167671107) | 3.701 d, 10.1 | peak at 3.650 d (1.4% off Gaia's), SDE 79 | 0.07% | 745 vs 731 (0.3 sigma) | not measured | Prsa TESS EB 3.6498 d; Gaia itself flags it eclipsing | known eclipsing pair, ruled out |
| 00937 (344947332) | 10.452 d, 11.5 | 55 on SPOC (one sector, 2 events) / 4.5 | 0.9% in that sector | at half Gaia's period only every second dip is deep (9,324 vs 358): the true gap is Gaia's 10.45 d | none (350 +- 259 ppm) | none | **unconfirmed signal**, see below |
| 00961 (41870248) | 0.724 d, 9.0 | 0.3 / 2.7 | | | | strong 2.83 d signal; VSX EA 2.8258 d, Prsa 2.8262 d | no dip at Gaia's period; known eclipsing pair at another period |
| 01189 (109061795) | 1.080 d, 9.8 | 0.3 / 3.2 | | | | none | no dip at Gaia's period; a strong 2.64 d signal (SDE 43) not followed up |
| 01024 (120674423) | 1.366 d, 10.2 | 0.5 / 1.7 | | | | none | no dip at Gaia's period; a strong 6.05 d signal (SDE 60) not followed up; planted fake missed |
| 01163 (372850612) | 4.928 d, 11.1 | 1.1 / 1.5 | | | | none | no dip at Gaia's period; a strong 2.61 d signal (SDE 335, upside down 260) looks like a pulsating or spotted star, not followed up |

- **Counts.** 6 of 10 stars show a dip at Gaia's period or a simple fraction (60%, Wilson 95% range 31-83%); upside down, the
  same fold never exceeds 5.6 signal-to-noise. 5 of the 10 are eclipsing pairs by the odd/even and second-dip tests or by
  the lists; 4 of those 5 are in VSX or the TESS eclipsing-binary catalogue (01046, 00870, 01161, 01114), 1 is not in any list we
  read (00907). Planted fake found in 8 of 10 stars (missed in 01024 and 00907; in 00907 the huge real signal fills the peak list).
- **Gaia-TROI-00907 (TIC 244352837)**, G 11.2, unlisted: 5.3% dips every 4.2054 d, odd and even differ by 4.2 sigma and there is a
  weak 1,434 ppm bump at phase 0.5. A 5% dip is deeper than a planet gives around a star this size, and unequal odd and even
  dips with a second dip point to two stars eclipsing each other. A new entry for
  VSX would need the project lead's go-ahead, none was submitted. No pixel test run: nothing left to vet as a planet.
- **Gaia-TROI-00937 (TIC 344947332), the only loose end.** The 26-day SPOC stretch has two 0.93% dips, 10.46 d apart, 4.8 hours
  long, and nothing halfway between. The later QLP sectors (to 1,844 days) show dips at Gaia's period only at 0.1-0.3%, and the
  upside-down QLP fold is just as strong (19.7 vs 17.8), so those sectors are noisy and say nothing for or against it. Two
  events in one sector cannot be told from a single bad stretch, and the signal was not reproduced in other data. **Unconfirmed
  signal at best; when in doubt downgrade. TRICERATOPS not run** (it needs a signal that survives the cheap tests, which this
  does not yet): unmeasured, never a pass. A follow-up could try the TESS full-frame images for sectors 24, 57, 77, 84.
- **Why were the other strong signals (01189, 01024, 01163) not followed?** They are not at Gaia's period, so they answer a different
  question; the periods are listed above for anyone who wants them.

## Hunch
Hunch (not a finding): Gaia's own REJECTED label is a good eclipsing-pair filter, since 5 of 10 rejected-but-unlisted bright stars
are pairs, while the 24 unrejected unlisted stars checked in TTS-0186 to 0194 held 1 pair. Test: the same count on rejected stars
5-30 would say whether the rejection rate for pairs holds at fainter magnitudes (ledger H-0195).

## Suggested test improvements
none. (The upside-down fold stayed below 5.6 for all ten and the six dips are far above it. The odd/even check here is by hand
in `s05_eb.py`; DIPLO's own gate was not run because none of the six is a candidate.)

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP of 5 Dec 2026); TIC via MAST; light curves via the shared
cache (NASA SPOC for all ten, MIT QLP for TIC 344947332's other sectors); lists via VizieR (Harvard copy answered every time,
Strasbourg not needed). No outage, no mirror switch. DIPLO 0.6.0, frozen cutoffs untouched. No verdicts-table rows were written
(this hunt line has no case); TRICERATOPS not run, see above. Write-up by hand (no Platform key use this run).
