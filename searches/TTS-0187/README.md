# TTS-0187: TESS check of five more bright Gaia transit candidates that are on no NASA list (ledger line B28b)

**Result: no dip at Gaia's period in any of the five stars, and no candidate.** Gaia's own transit list says each of these
stars dims regularly; TESS shows nothing at that period or at the simple fractions and multiples tried. A planted fake planet
was found in all five, so the search could have seen one. Together with TTS-0186 that is 0 of 9 measured stars.

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim like a planet crossing the star (`vari_planetary_transit`). 468 are on
no TOI, CTOI or NASA list. The scouting thread (`ops/astrobot/dr4_scout/`) picked the 14 brightest clean ones; TTS-0186 did
rows 1-5, this run does rows 6-10 (`transit_shortlists.csv`, set bright14). If Gaia's dippers are mostly real, TESS should see
the dips; if not, Gaia's period may be wrong or the signal noise or a variable star.

## What was done (`scripts/s01_tic.py`, `s02_search.py`, `s03_fold.py`; `data/`)
Same steps as TTS-0186, unchanged:
1. Matched each Gaia position to the TESS Input Catalog (MAST, within 15 arcsec, Gaia G within 0.5 mag): 5 of 5 matched, one
   star each in range (`data/sample.csv`). All five were observed in 3-23 TESS sectors.
2. Light curves via the cache: NASA 2-minute (SPOC) for four stars, MIT QLP for TIC 324823667 (no SPOC curve).
3. DIPLO 0.5.0 periodic search (frozen `periodic_gates_v8` cuts, nothing changed), 0.4-15 d, real, upside down, and with one
   planted fake (2,000 ppm, 2.5 h, 3.3 d). Looked for peaks within 2% of Gaia's period times 1/3, 1/2, 2/3, 1, 3/2, 2, 3.
4. A direct fold at the same seven periods using Gaia's own duration, best phase, real and upside down (`data/fold.csv`).
No odd/even, pixel, literature or TRICERATOPS step was run: there is no signal to vet.

## What we found (`data/numbers.json`, `data/fold.csv`, `data/search.jsonl`)
| Star (TIC) | Gaia period | Curve, span | Fold at Gaia period: real / upside down (signal-to-noise) | Best of 7 periods, real / upside down | Planted fake found |
| --- | --- | --- | --- | --- | --- |
| Gaia-TROI-00889 (158016317) | 6.990 d | SPOC, 1,493 d | 3.2 / 2.5 | 6.1 (at 2x) / 3.6 | yes |
| Gaia-TROI-00980 (235928564) | 2.878 d | SPOC, 1,979 d | 2.2 / 1.6 | 3.3 / 3.3 | yes |
| Gaia-TROI-01289 (389687751) | 0.860 d | SPOC, 1,854 d | 1.8 / 2.8 | 2.3 / 3.7 | yes |
| Gaia-TROI-00893 (316414666) | 2.389 d | SPOC, 1,494 d | 2.8 / 2.7 | 4.4 / 3.6 | yes |
| Gaia-TROI-01292 (324823667) | 3.592 d | QLP, 2,550 d | 3.6 / 2.9 | 5.9 / 7.9 | yes |

- Nothing at Gaia's own period reaches 4 signal-to-noise, and the upside-down curve does about as well as the real one,
  which is what noise looks like. The largest number is 6.1 for 00889 at twice Gaia's period (14 d); with only a few dips
  at that period and seven periods tried it is not convincing, and the full search has no peak near it (its strongest real
  peak is 0.587 d, SDE 8.9, below the upside-down 10.1). Not supported; when in doubt, not a lead.
- 01292's upside-down fold (7.9) beats the real one (5.9): noise or variable-star wobble.
- Search peaks within 2% of a Gaia ratio appeared in 00980, 01289 and 00893, but in 00980 and 01289 the upside-down search
  had as strong ones (01289: SDE 7.9 real vs 8.6 upside down at half Gaia's period), so they are noise. 00893's strongest
  real peak is 15.01 d (SDE 13.1, upside down 9.0), at the search's edge and not a Gaia ratio. Looking at its dips, one
  event (+1,700 ppm in a 45-point comparison) carries it and the others are 0-180 ppm or missing; a single outlier or
  systematic, not a repeating dip. Not followed up.
- TESS limits at Gaia's period (depth fit at the best phase): about 90-280 ppm; Gaia's depth column (8-14, units unverified)
  would be far larger if it meant parts per thousand, so TESS and Gaia disagree on size as well as on whether there is a dip.

## Counts for the hunch (lead H-184006 / ledger H-0186)
This run: 0 of 5 measured stars dip at Gaia's period, planted fake found in 5 of 5. With TTS-0186 (4 measured): **0 of 9**,
95% range 0-30% (Wilson). One more run (B28c, 4 stars) completes the bright14 set.

## Hunch
Hunch (not a finding): the pattern holds so far. Nine of nine bright Gaia-listed dippers on no NASA list show no TESS dip at
Gaia's period (95% range 0-30%), so Gaia's transit list for bright stars is probably mostly period errors or noise rather
than planets. Test: B28c (the last four bright14 stars), then the same on a random sample of the other unlisted stars.

## Suggested test improvements
none.

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP, 5 Dec 2026); TIC via MAST (no timeout); light curves
via the cache (NASA SPOC, MIT QLP); sector lists via MAST. No outage; no mirror needed. Scripts in `scripts/` (copied from
TTS-0186, unchanged), data in `data/`. The write-up was drafted by hand, not by Haiku.
