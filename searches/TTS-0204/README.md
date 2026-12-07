# TTS-0204: TESS check of fourteen more Gaia transit candidates that are on no NASA list (ledger line B28m)

**Result: no planet candidate.** Of 14 stars, 12 have TESS light curves and 4 dip at Gaia's period (4 of 12, 95% range
14-61%). One of the four, TIC 365662265 (5.64 days), is already on a published TESS candidate list (Roth et al. 2026, "T16"),
and a fifth star, TIC 145460365, is on the same list at three times Gaia's period, so neither is new. One, TIC 54788537, is
**ruled out** (DIPLO's LEO-Vetter test calls it a false alarm and the dip does not come back in held-out data). The other two,
**TIC 339045240** (3.44 days) and **TIC 114150604** (1.13 days), are giant-sized (about 1.3 and 1.6 times Jupiter's size),
pass the pixel test (the dip is on the target star) and are on no list we could check, but **fail DIPLO's star-density test**.
That test used a star size 30-47% smaller than Gaia's own estimate, so the failure itself is in doubt (see "Suggested test
improvements"). Both stay **unconfirmed signals (giant-sized)**, not candidates. Two stars have no usable TESS data.

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim like a planet crossing the star (`vari_planetary_transit`); 468 are on
no TOI, CTOI or NASA list. The scouting thread (`ops/astrobot/dr4_scout/`) screened them with a crude rule written once and
not tuned (the "clean" filter in its README), which leaves 160. This run takes rows 95-110 of that list sorted by brightness
(Gaia G 13.80 to 14.00, `data/rows95_110.csv`; `scripts/s00_rows.py` rebuilds the list and checks that rows 79-94 match
TTS-0203 exactly). Two of the 16 (Gaia-TROI-01124 and 01293) were already checked in TTS-0192, which leaves 14
(`data/shortlist.csv`). If Gaia's dippers are real, TESS, which stares at the same stars for weeks, should see the dips at
Gaia's period.

## What was done (`scripts/`, `data/`)
Scripts are copies of TTS-0203's with this run's rows and star lists, DIPLO 0.8.0 (the pinned version) and its frozen tests,
unchanged (`periodic_gates_v10` cheap tests, `deep_tests_v9` expensive tests).
1. TIC match by position (15 arcsec, Gaia G within 0.5 mag): 14 of 14 matched (`data/sample.csv`). The TIC (version 8.2) was
   read from VizieR's Harvard copy (`IV/39/tic82`), the same release MAST serves. TIC 46489969 (Gaia-TROI-01073) has no TESS
   sector at all; TIC 417949878 (00904) was observed in 4 sectors but has no SPOC or QLP light curve. Both are *not measured*.
2. Light curves via the shared cache: MIT QLP for all 12 measured stars (none has a NASA 2-minute curve).
3. DIPLO periodic search (frozen `periodic_gates_v8` mask, as in TTS-0200 to 0203), 0.4-15 d, **real and upside down**, plus
   **one planted fake** per star (2,000 ppm, 2.5 h, 3.3 d) (`data/search.jsonl`).
4. A direct fold at Gaia's period and at 1/3, 1/2, 2/3, 3/2, 2 and 3 times it, with Gaia's duration, real and upside down
   (`data/fold.csv`, summary `data/numbers.json`). The rule for "dips at Gaia's period", unchanged since TTS-0198: fold
   signal-to-noise at least 7 and more than twice the upside-down fold.
5. For the 4 stars that dip and TIC 145460365 (strong signal at 3 times Gaia's period): DIPLO's cheap tests
   (`data/gates_v10.json`, `logs/s05.log`), a hand odd/even and half-cycle check (`logs/s07.log`), NASA's and other published
   lists (`transit.known`: TOI and CTOI lists of 5 Dec, SPOC TCEs, T16, NASA archive; **NASA's TESS-SPOC full-frame detection
   reports, read at MAST** 08:44 UTC), the TESS Ten Thousand and SuperWASP eclipsing-pair lists and VSX (`data/lists.json`,
   VizieR Harvard copy), and the literature look-up (`data/literature/`).
6. New this slice, because the time box allowed it: for the 3 giant-sized signals not on any list, DIPLO's pixel test
   (`scripts/s10_pixel.py`, `data/pix_*.json`) and the full set of expensive tests (`scripts/s11_deep.py`, `data/deep_*.jsonl`:
   star density, transit shape, LEO-Vetter, hold-out, Gaia flags), with TRICERATOPS for anything not ruled out. Bright
   neighbours within 42 arcsec from the TIC (`logs/s09_neighbours.log`).

## What we found (`data/numbers.json`, `data/fold.csv`)
| Gaia candidate (TIC) | Gaia period | Curve, span | Fold at Gaia period, real / upside down (S/N) | Planted fake found | TESS depth at Gaia period (ppm) |
| --- | --- | --- | --- | --- | --- |
| 01176 (145460365) | 1.531 d | QLP, 2,226 d | 3.4 / 2.2 | no | 2,484 |
| **01072 (339045240)** | 3.437 d | QLP, 1,850 d | **17.7 / 5.0** | no | (dip 6,738) |
| 01003 (99356859) | 2.254 d | QLP, 2,226 d | 3.6 / 2.0 | no | 2,499 |
| 01278 (382070713) | 11.758 d | QLP, 2,523 d | 3.3 / 2.1 | yes | 637 |
| 00978 (387883981) | 0.586 d | QLP, 1,924 d | 1.5 / 1.6 | yes | 196 |
| **00862 (54788537)** | 2.712 d | QLP, 1,844 d | **12.1 / 3.7** | yes | (dip 7,627) |
| 01028 (262138723) | 5.940 d | QLP, 1,487 d | 3.6 / 2.9 | no | 4,560 |
| 01130 (469164601) | 10.857 d | QLP, 2,527 d | 2.0 / 0.5 | no | 6,649 |
| **01067 (114150604)** | 1.133 d | QLP, 763 d | **19.0 / 4.5** | no | (dip 11,651) |
| 01073 (46489969) | 0.758 d | never observed by TESS | not measured | not measured | not measured |
| 00904 (417949878) | 3.009 d | no SPOC or QLP curve | not measured | not measured | not measured |
| **01290 (365662265)** | 5.637 d | QLP, 2,550 d | **16.6 / 7.4** | no | (dip 5,693) |
| 00958 (295301665) | 1.906 d | QLP, 1,901 d | 3.0 / 3.0 | no | 990 |
| 01102 (261155853) | 1.967 d | QLP, 357 d | 3.3 / 1.5 | yes | 721 |

- **Eight measured stars, no dip at Gaia's period.** The planted fake was found in 4 of 12 stars (33%, 95% range 14-61%),
  about as low as in TTS-0203 (3 of 13). These stars are faint (G 13.8-14.0) and have only MIT QLP data, so "no dip" on them
  only rules out dips above the depth in the last column. This slice is a **weak negative**.
- **TIC 339045240 (Gaia-TROI-01072), 3.437 days: unconfirmed signal, giant-sized.** A dip of about 0.7-0.8% (DIPLO 7,550 ppm;
  odd cycles 7,880 +- 550, even 6,670 +- 550 ppm, 1.6 sigma apart) every 3.4371 d (Gaia 3.4370 d), 27 dips in 5 years, about
  3.3 hours long; no dip half a cycle later (100 +- 430 ppm). Gaia saw a deeper dip (10.3 mmag, about 0.95%), as expected if
  fainter neighbours dilute TESS's view. It passes every cheap test except giant size (`G3_size` 14.4 vs 8 Earth radii, on the
  TIC's 1.46 solar-radius star), the pixel test (the target is the best host), LEO-Vetter, the transit-shape test (a large
  body ruled out) and the hold-out test (seen again in held-out data, S/N 7.3). It **fails the star-density test** (4.8
  sigma): the dip's shape says the star is less dense than DIPLO's estimate. But DIPLO's estimate uses a star radius of 0.77
  solar radii, while Gaia's FLAME says 1.30 and the TIC 1.46 (DIPLO flags this itself, `stellar.gaia_radius`, 17.9 sigma).
  With the TIC size and mass (1.46, 1.12) the density is 0.36 solar, inside the range the dip allows (0.30-0.93). On no TOI,
  CTOI, TCE or T16 list; **no NASA TESS-SPOC full-frame detection report**; not in the TESS Ten Thousand or SuperWASP lists or
  VSX. The only paper the look-up finds is the Gaia DR4 transit-candidate paper itself (arXiv 2612.03385), which is where this
  list comes from. TRICERATOPS was skipped by DIPLO because the density test had already ruled it out: **not measured**.
- **TIC 114150604 (Gaia-TROI-01067), 1.133 days: unconfirmed signal, giant-sized.** A dip of about 1.2% (odd 12,290 +- 880,
  even 12,320 +- 990 ppm) every 1.1328 d (Gaia 1.13277 d), 28 dips in 2 years, no half-cycle dip (620 +- 630 ppm). Passes every
  cheap test except giant size (`G3_size` 18.4); DIPLO marks its strongest search peak a copy (`dup_of`) of a second peak at
  the same period, so the signal row used is the second one. Pixel test pass, LEO-Vetter pass; the hold-out and shape tests
  are not decisive (too noisy). It **fails the star-density test** (3.3 sigma) with DIPLO's radius of 1.04 solar radii,
  where Gaia FLAME says 1.49 and the TIC 1.54; with the TIC size the density (0.34) would fall inside the allowed range
  (0.18-0.87). On no list checked, no NASA full-frame report, no paper found. TRICERATOPS skipped by DIPLO: **not measured**.
- **TIC 54788537 (Gaia-TROI-00862), 2.712 days: ruled out.** A 0.8% dip; DIPLO's cheap tests fail only giant size (16.0), but
  a hand odd/even check finds alternate dips of 10,320 and 6,380 ppm (3.0 sigma apart), the sign of two stars eclipsing each
  other every 5.42 days; an equally bright star sits 19.6 arcsec away; LEO-Vetter calls it a false alarm and the dip is
  missing from held-out data (S/N 0.8 where 7.5 was expected). The pixel test puts the dip on the target.
- **TIC 365662265 (Gaia-TROI-01290), 5.637 days: not new.** A 0.6% dip, already on T16 (Roth et al. 2026, 5.6344 d); fails
  DIPLO's known-signal test and giant size (9.5). The upside-down search also peaks at the same period (SDE 12.7).
- **TIC 145460365 (Gaia-TROI-01176): not new.** No dip at Gaia's 1.531 d, but a signal at 4.592 d, three times Gaia's period
  (fold S/N 9.3 vs 2.9), which is on T16 at 4.5905 d; it fails four cheap tests. Gaia's period may be a third of the true one.
- **Two strong signals elsewhere, not counted.** TIC 295301665 (00958): 8.005 d, also in the upside-down copy (star
  variability). TIC 469164601 (01130): a peak at the 15-day edge of the search (a slow trend).
- **Counts for lead H-0194.** 4 of 12 measured stars dip at Gaia's period (95% range 14-61%). Adding the running count (10 of
  79 after TTS-0203) gives 14 of 91 measured unlisted stars (15%, 95% range 9-24%). Every one of the fourteen is giant-sized,
  shows signs of a star pair, or is already on another list. Two more stars from this list are on T16 (five in all, with
  TTS-0200, 0201 and 0203).

## Hunch
Hunch, not a finding: TIC 339045240's and TIC 114150604's density failures probably come from DIPLO's star size, not from
the dips. Both stars are 570-900 parsecs away, where dust makes a star look fainter and so, to DIPLO, smaller; Gaia FLAME and
the TIC both give sizes 30-47% larger, and with those sizes both densities fall inside the range the dips allow
(`data/deep_339045240.jsonl`, `data/deep_114150604.jsonl`). Redoing the density test by hand with Gaia FLAME's radius and
mass, as information only, would test it (ledger lead H-0204). Even if it holds, both bodies are giant-sized, so they would
stay unconfirmed signals until TRICERATOPS and a size estimate say more.

## Suggested test improvements
- **Star-density test uses a star size that ignores dust (likely).** DIPLO's `stellar.density_match` takes the star's radius
  from its own estimate, which ignores dust; on distant stars it comes out much smaller than Gaia FLAME's and the TIC's. This
  run: 3 of 3 stars given the expensive tests were flagged by DIPLO's own `stellar.gaia_radius` check (radius 30-41% below
  FLAME), and all 3 failed the density test; with the TIC's radius and mass all 3 would fall inside the allowed range
  (`data/deep_*.jsonl`). The same thing happened to TIC 210523180 in TTS-0198, so this is now 4 stars in 2 independent runs.
  **Cost side:** one of the three (TIC 54788537) would then pass density but is still ruled out by LEO-Vetter and the
  hold-out test, so on this run the change would let no false positive through; that is 1 star, too few for a rate. How
  often the current rule correctly rules out real star pairs is not measured. Added to the existing finding line in the
  ledger, not as a new one.

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP of 5 Dec 2026). TIC 8.2 from VizieR's Harvard copy
(`IV/39/tic82`); TESS sectors from MAST TESScut; light curves via the shared cache (MIT QLP); TOI, CTOI, TCE, T16 and NASA
archive lists from DIPLO's saved copies (TOI and CTOI fetched 5 Dec 2026 15:47 UTC, T16 26 Nov, TCE file 26 Nov); NASA's
TESS-SPOC full-frame reports from MAST (6 Dec 08:44 UTC). Pair lists and VSX via VizieR (Harvard copy). Gaia DR3 for the
pixel and expensive tests through DIPLO's own archive copies. Literature via `tools/literature.py` through
`scripts/lit_wrap.py` (copied from TTS-0203): **SIMBAD was not reached** (the Harvard copy timed out, the Strasbourg copy
answered HTTP 404, 6 Dec ~08:50 UTC), so SIMBAD names and references are *not measured*; ADS and VizieR answered (20 of 22
look-ups per star). Verdicts run `2026-12-06_gaia-dr4-troi-unlisted-rows95-110_64de4d`. DIPLO 0.8.0 in a fresh virtual
environment. Topic intro drafted with the Platform credit; this README written by hand to stay in the time box.
