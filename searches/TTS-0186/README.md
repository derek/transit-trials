# TTS-0186: TESS check of five bright Gaia transit candidates that are on no NASA list (ledger line B28a)

**Result: no dip at Gaia's period in any of the five stars, and no candidate.** Gaia's own transit list says each of these
five stars dims regularly; TESS shows nothing at that period, at half or double it, or at the other simple fractions
tried. For four stars the test is solid (a planted fake planet was found in each). For the fifth (Gaia-TROI-01128) TESS
data are too short to say (**unmeasured**, never a pass).

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim like a planet crossing the star (`vari_planetary_transit`). 468
are on no TOI, CTOI or NASA list. The scouting thread (`ops/astrobot/dr4_scout/`) picked the 14 brightest clean ones;
this run takes rows 1-5 of that set (`transit_shortlists.csv`, set bright14). If Gaia's dippers are mostly real, TESS
(which stares at the same stars for weeks) should see the dips. If it does not, Gaia's period may be wrong or the signal
may be noise or a variable star.

## What was done (`scripts/s01_tic.py`, `s02_search.py`, `s03_fold.py`; `data/`)
1. Matched each Gaia position to the TESS Input Catalog (MAST, within 15 arcsec, Gaia G within 0.5 mag): all 5 matched,
   one star each in range (`data/sample.csv`). All five have TESS coverage (5-11 sectors each, full-frame list from MAST).
2. Light curves via the shared cache: NASA 2-minute (SPOC) for four stars, MIT QLP for TIC 39978322 (no SPOC curve).
   Only the sectors with a 2-minute or QLP curve are used, so the time span is shorter than all coverage (`numbers.json`).
3. DIPLO 0.5.0 periodic search (frozen `periodic_gates_v8` cuts, nothing changed), 0.4-15 d, **real and upside down**,
   plus **one planted fake** per star (2,000 ppm, 2.5 h, 3.3 d). Looked for peaks within 2% of Gaia's period times 1/3, 1/2,
   2/3, 1, 3/2, 2 and 3.
4. A direct fold at the same seven periods with Gaia's own duration, best phase, real and upside down (`data/fold.csv`).
No odd/even, pixel, literature or TRICERATOPS step was run: there is no signal to vet.

## What we found (`data/numbers.json`, `data/fold.csv`)
| Star (TIC) | Gaia period | Curve, span | Fold at Gaia period: real / upside down (signal-to-noise) | Best of 7 periods, real / upside down | Planted fake found |
| --- | --- | --- | --- | --- | --- |
| Gaia-TROI-00932 (345991490) | 4.382 d | SPOC, 50 d | 2.5 / 2.5 | 4.1 / 3.8 | yes |
| Gaia-TROI-00891 (39978322) | 1.120 d | QLP, 787 d | 1.6 / 2.2 | 3.1 / 2.8 | yes |
| Gaia-TROI-01265 (248127840) | 1.180 d | SPOC, 761 d | 2.3 / 1.9 | 4.2 / 3.0 | yes |
| Gaia-TROI-00884 (147559366) | 0.951 d | SPOC, 1,497 d | 2.4 / 3.0 | 3.4 / 3.0 | yes |
| Gaia-TROI-01128 (355224625) | 1.262 d | SPOC, 24 d | 3.9 / 3.6 | 4.6 / 4.4 | **no (unmeasured)** |

- Nothing reaches 5 signal-to-noise at any period, and the upside-down curve does as well as the real one, which is what
  noise looks like. Two stars had a search peak near half Gaia's period (01265 at 0.507, 00884 at 0.499, 0.494), but the
  upside-down search's strongest peak was as high (01265: 12.2 vs 7.8 SDE; 00884: 9.7 vs 9.9), so they are noise.
- 01128 has only 944 usable points in 24 days (one sector of the 11 that observed it), and the planted fake was not found
  (4 of 5 found, 95% range 38-96%). It also has a strong 0.605 d wave that is stronger upside down (SDE 86 vs 32): noisy.
  That star stays **unmeasured**; the other four are measured.
- Depths: TESS limits at Gaia's period are 90-220 ppm for the four measured stars. Gaia's depth column
  (7-39, units unverified) would be far larger if it meant parts per thousand or milli-magnitudes, so TESS and Gaia
  disagree on size as well as on whether there is a dip.

## Hunch
Hunch (not a finding): if none of the next nine bright Gaia-listed dippers show a dip either, Gaia's transit list for
bright stars is mostly period or noise errors rather than planets, and the 468 "unlisted" are unlisted because there is
nothing there. 0 of 4 measured stars here show a dip (95% range 0-49%, a tiny sample). Test: the remaining bright14 rows
(ledger B28b and B28c).

## Hunch follow-up
Not a hunch test run. The scouting leads H-184006 (bright14) and H-184008 (long-period five) are not settled by 5 stars;
B28b and B28c finish the bright14 count.

## Suggested test improvements
none. (One planted fake missed on one star with 24 days of data; that is a short light curve, not a gate weakness.)

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP, 5 Dec 2026); TIC via MAST; light curves via the
shared cache (NASA SPOC, MIT QLP); sector lists from MAST. No outage; no mirror needed. Scripts in `scripts/`, data in
`data/` (`sample.csv`, `search.jsonl`, `fold.csv`, `numbers.json`). The write-up was drafted by hand, not by Haiku.
