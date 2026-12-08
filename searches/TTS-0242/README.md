# TTS-0242: TESS check of 20 more Gaia transit candidates that Gaia's own review rejected (hunch H-0195)

**Result: no planet candidate, and the hunch is inconclusive. 11 of the 19 stars TESS could measure dip at Gaia's period (58%,
95% range 36-77%) and 13 do if simple fractions of it count (68%, 46-85%). Every dip is deep (0.7% to 2.2%) and 12 of the 13
show signs of two stars eclipsing each other, so Gaia's reviewers were right to reject them.** One star (TIC 279773873) dips
1.6% with no sign of a second star, but a dip that size on that star is about 1.9 Jupiter radii, too big for a planet, and Gaia
itself flags it as an eclipsing pair. TRICERATOPS was not run (nothing survived the cheap tests): unmeasured, never a pass.

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim like a planet crossing the star. 468 are on no TOI, CTOI or NASA list, and
Gaia's own reviewers marked 71 of those REJECTED. The first ten (brightest) were checked in TTS-0196: 5 were pairs of stars.
This run takes the next twenty, rejected stars 11 to 30 by brightness (G 11.5 to 12.7; `data/shortlist.csv`, from
`ops/astrobot/dr4_scout/gaia_troi_not_on_nasa_toi_lists.csv`). These stars are on Gaia's list on purpose: the question is whether
Gaia's "rejected" label picks out eclipsing pairs. If a rejection was too strict, TESS should show a clean dip at Gaia's period
with no sign of two stars.

## What was done (`scripts/`, `data/`; scripts copied from TTS-0196, changes below)
1. TIC match by position (MAST, 15 arcsec, Gaia G within 0.5 mag): 20 of 20 matched (`data/sample.csv`).
2. Light curves via the shared cache: NASA SPOC 2-minute for 13, MIT QLP full-frame for 6. **Gaia-TROI-01075 (TIC 276805374) has no
   TESS sector at all**, so it is unmeasured. DIPLO 0.13.0 periodic search (frozen `periodic_gates_v11` cuts, nothing changed),
   0.4-15 d, real and upside down, plus one planted fake per star (2,000 ppm, 2.5 h, 3.3 d) (`scripts/s02_search.py`,
   `data/search.jsonl`). The only change from TTS-0196's script is the gates version (v8 to v11).
3. A direct fold at Gaia's period times 1/3, 1/2, 2/3, 1, 3/2, 2, 3 with Gaia's duration, real and upside down
   (`scripts/s03_fold.py`, `data/fold.csv`, summary `data/numbers.json`).
4. For the 13 stars that dip: period refined (starting from the search's own peak, a finer grid than TTS-0196's), box width chosen
   from five, odd/even depths, depth at phase 0.5, real and upside down (`scripts/s05_eb.py`, `data/eb_checks.json`). Noise is the
   scatter outside the dip; "sigma" is the difference divided by the two depth errors.
5. Known-pair lists for the 13: TESS Ten Thousand, SuperWASP false-positive list, Prsa+2022 TESS eclipsing-binary catalogue, VSX
   (VizieR Harvard copy answered every time; `scripts/s06_lists.py`, `data/lists.txt`).

## What we found
Dip = best fold signal-to-noise at that ratio. "Pair" = odd and even dips differ, or a second dip at phase 0.5, by more than 3 sigma.
Upside-down fold signal-to-noise for the dippers is 2 to 8 (at Gaia's period; the exception is Gaia-TROI-00866, 37, a pair with a
strong second dip, not looked into further).

| Gaia-TROI (TIC) | Gaia P (d), G | Dip (fold S/N real) | Depth | Odd vs even (ppm, sigma) | Second dip (sigma) | Lists | Reading |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 00866 (140836701) | 1.411, 11.6 | 182 at P | 1.07% | 10,891 / 10,510 (3.6) | 1,501 (13.6) | none | unlisted pair |
| 01214 (332632659) | 4.356, 12.1 | 167 at P | 1.09% | 13,243 / 4,052 (11.2) | none | SuperWASP EB at 2.178 d (half of Gaia's) | known pair, Gaia's period is twice the true one |
| 01241 (413105542) | 1.824, 12.3 | 70 at P | 0.90% | 9,329 / 8,491 (3.2) | none | none | unlisted pair (marginal, 3.2 sigma) |
| 01104 (369988687) | 1.203, 12.3 | 216 at P | 1.19% | 11,436 / 12,100 (6.4) | none | Prsa TESS EB catalogue, 2.406 d (twice Gaia's) | known pair |
| 01165 (238308037) | 2.415, 12.4 | 183 at P | 0.91% | 9,448 / 8,833 (5.1) | 488 (5.2) | none | unlisted pair |
| 01228 (301397538) | 4.849, 12.4 | 120 at P | 2.16% | 20,687 / 25,474 (16.2) | 1,155 (3.8) | none | unlisted pair |
| 01237 (395396499) | 2.135, 12.5 | 151 at P | 1.21% | 11,794 / 12,256 (3.2) | 323 (2.7) | none | unlisted pair (marginal, 3.2 sigma) |
| 00038 (279773873) | 1.692, 12.6 | 106 at P | 1.61% | 16,109 / 15,858 (1.0) | 685 (1.4) | none; Gaia flags it as an eclipsing pair | no pair signs in one 24-day SPOC stretch; too big for a planet (~1.9 Jupiter radii), ruled out |
| 01200 (866978) | 2.429, 12.6 | 49 at P/2 (46 at P) | 1.69% | 18,607 / 4,987 (17.8) at P/2 | none | none | unlisted pair, true period is half Gaia's |
| 00036 (470993218) | 7.061, 12.6 | 96 at P | 1.82% | 18,915 / 17,607 (4.5) | 485 (1.5) | none | unlisted pair |
| 00940 (197752624) | 0.523, 12.6 | 224 at P | 1.02% | 10,338 / 10,047 (3.0) | none | none | unlisted pair (marginal, 3.04 sigma) |
| 01207 (218886950) | 0.964, 12.7 | 80 at P | 0.69% | 6,397 / 7,159 (4.1) | 3,916 (33.6) | none | unlisted pair |
| 00850 (192654068) | 2.247, 12.7 | 84 at 2P/3 (16 at P) | 1.51% | 15,966 / 14,116 (5.7) | none | none; Gaia flags it as an eclipsing pair | unlisted pair, dips at two-thirds of Gaia's period |

Six stars show no dip at Gaia's period or a simple fraction (real fold under 3.3, upside-down under 4.4): Gaia-TROI-01113, 01294,
01069 and 01041 are **clean negatives** (the planted fake came back in each); 00879 and 00923 are **not a clean negative** because
the planted fake was missed (00923 also has only 23 days of data), so they are unmeasured for this search. The 20th star, 01075,
was never observed by TESS.

- **Counts.** 13 of 19 dip at Gaia's period or a simple fraction (68%, Wilson 95% range 46-85%); 11 of 19 at Gaia's period itself
  (58%, 36-77%). The two VSX "EP" entries near 00038 and 00036 are Gaia's own planetary-transit table rows at different periods
  (5.08 d and 2.60 d), not eclipse entries, and do not count as lists.
- **Planted fakes.** Found in 9 of 19 stars (11.5-12.0 mag: 2 of 4, 12.0-12.5: 4 of 7, 12.5-13.0: 3 of 8; no bin under 1 in 4). 8 of
  the 10 misses are stars with a huge real dip that fills the peak list; the other two are 00879 and 00923, listed above as
  unmeasured.
- **Lists.** Of the 12 pairs, 2 are in a list (01214, 01104) and 10 are in none of TESS Ten Thousand, SuperWASP,
  Prsa+2022 or VSX (all four were read, Harvard copy, no outage). Nothing was submitted anywhere; a VSX entry would need the project
  lead's go-ahead. These are eclipsing pairs, not planet candidates.

## Hunch follow-up
Lead H-0195 (TTS-0196: Gaia's REJECTED label is a good eclipsing-pair filter). The test ran as written on rejected stars 11-30.
**Verdict: inconclusive.** The pre-written bar was a share of measured stars that dip at Gaia's period and are pairs above 40%, and
above the 2-38% of the unrejected stars (TTS-0186 to 0194). Counted that way 10 of 19 qualify: 53% (95% range 32-73%)
(01214, 01104, 01165, 01228, 00866, 00036, 01207 plus 01241, 01237 and 00940, whose odd/even differences are only 3.2, 3.2 and 3.0
sigma). Without those three marginal stars it is 7 of 19, 37% (19-59%). Counting the two that dip at a fraction of Gaia's period
(01200, 00850) it is 12 of 19, 63% (41-81%). The range overlaps both the 40% bar and the unrejected stars' range, and the answer flips
on three borderline stars, so by "when in doubt, not held up" this is inconclusive. Pooled with TTS-0196's 5 of 10 it is 15 of 29
(52%, 34-69%). Source: `data/eb_checks.json`, `data/numbers.json`.

## Hunch
Hunch: none this run (the open one above is followed up, not renewed).

## Suggested test improvements
none. (No DIPLO gate was run: no star was a candidate. The pair check is the hand script `s05_eb.py`.)

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP of 5 Dec 2026); TIC via MAST; light curves via the shared
cache (NASA SPOC 13 stars, MIT QLP 6); lists via VizieR Harvard copy (answered every time; no mirror switch). DIPLO 0.13.0, frozen
cutoffs untouched. No verdicts-table rows were written (this hunt line has no case and ran no DIPLO gate, as in TTS-0196).
TRICERATOPS not run, see above. Write-up by hand (no Platform key use this run).
