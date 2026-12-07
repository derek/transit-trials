# TTS-0200: TESS check of sixteen more Gaia transit candidates that are on no NASA list (ledger line B28j)

**Result: no planet candidate.** Of 16 stars, 15 have TESS light curves and 2 of those dip at Gaia's period (13%, 95%
range 4-38%). Both dips are giant-sized and both fail DIPLO's flatness test, so they are **unconfirmed signals**, not
candidates. One of them, TIC 106734003 (8.14 days), is already on a published TESS candidate list (Roth et al. 2026, "T16"),
so it is not new. The other, **TIC 343804430** (1.743 days, a 0.87% dip), is on no list we checked. A third star dips near
Gaia's period but not clearly more than its upside-down copy, so it does not count. The other 12 show no dip. One star was
never observed by TESS (*not measured*).

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim like a planet crossing the star (`vari_planetary_transit`); 468 are on
no TOI, CTOI or NASA list. The scouting thread (`ops/astrobot/dr4_scout/`) screened them with a crude rule written once and
not tuned (the "clean" filter in its README), which leaves 160. This run takes rows 47-62 of that list sorted by brightness
(Gaia G 12.85 to 13.03, `data/rows47_62.csv`; the rebuild reproduces rows 15-30 and 31-46 of TTS-0194 and TTS-0198 exactly).
None of the 16 was in an earlier search folder (`data/shortlist.csv`). If Gaia's dippers are real, TESS, which stares at the
same stars for weeks, should see the dips at Gaia's period. The ledger line was first claimed by the 02:16 UTC run, which left
a stale lock and pushed nothing, so this run took it over.

## What was done (`scripts/`, `data/`)
Scripts are copies of TTS-0198's (`s02` uses 4 worker processes instead of 6; `s06` and `s08` have this run's star lists).
1. TIC match by position (MAST, 15 arcsec, Gaia G within 0.5 mag): 16 of 16 matched (`data/sample.csv`).
2. Light curves via the shared cache: NASA 2-minute (SPOC) for 5 stars, MIT QLP for 10. TIC 318806793 (Gaia-TROI-01076) was
   never in any TESS sector: *not measured*.
3. DIPLO 0.7.2 periodic search (frozen `periodic_gates_v8` mask, as in TTS-0198), 0.4-15 d, **real and upside down**, plus
   **one planted fake** per star (2,000 ppm, 2.5 h, 3.3 d) (`data/search.jsonl`).
4. A direct fold at Gaia's period and at 1/3, 1/2, 2/3, 3/2, 2 and 3 times it, with Gaia's duration, real and upside down
   (`data/fold.csv`, summary `data/numbers.json`). The rule for "dips at Gaia's period", the same as in TTS-0198: fold
   signal-to-noise at least 7 and more than twice the upside-down fold.
5. For the stars that dip, and for two strong signals at other periods: DIPLO's cheap tests (`periodic_gates_v9`, unchanged,
   `data/gates_v9.json`), a hand odd/even and half-cycle check (`logs/s07.log`), NASA lists (TOI, CTOI, SPOC TCE, TESS-SPOC
   full-frame reports, other published lists), the TESS Ten Thousand and SuperWASP eclipsing-pair lists and VSX
   (`data/lists.json`, VizieR Harvard copy), and the literature look-up for the three that dip (`data/literature/`).

## What we found (`data/numbers.json`, `data/fold.csv`)
| Gaia candidate (TIC) | Gaia period | Curve, span | Fold at Gaia period, real / upside down (S/N) | Planted fake found | TESS depth at Gaia period (ppm) |
| --- | --- | --- | --- | --- | --- |
| 01194 (191489289) | 1.905 d | QLP, 2,229 d | 3.3 / 3.1 | yes | 579 |
| 01250 (67989736) | 0.512 d | QLP, 24 d | 1.6 / 1.4 | no | 260 |
| 01048 (144379144) | 14.368 d | SPOC, 764 d | 3.1 / 2.3 | yes | 523 |
| 01112 (200324085) | 2.726 d | SPOC, 759 d | 3.0 / 2.8 | yes | 373 |
| 01297 (76756738) | 0.525 d | QLP, 2,550 d | 0.7 / 0.5 | no | 734 |
| 01296 (128798740) | 1.757 d | SPOC, 22 d | 4.4 / 2.9 | no | 1,537 |
| 01269 (71859475) | 1.265 d | QLP, 25 d | 1.9 / 2.3 | yes | 472 |
| **01147 (106734003)** | 8.143 d | QLP, 2,554 d | **34.7 / 9.7** | yes | (dip 3,982) |
| 01036 (78433190) | 0.949 d | QLP, 811 d | 2.0 / 3.7 | yes | 329 |
| 01090 (321764759) | 2.139 d | SPOC, 757 d | 1.7 / 2.0 | yes | 317 |
| **01236 (343804430)** | 1.743 d | QLP, 2,552 d | **52.1 / 15.6** | no | (dip 8,131) |
| 01259 (328812652) | 2.027 d | QLP, 2,552 d | 2.8 / 1.2 | yes | 404 |
| 01076 (318806793) | 3.724 d | none | *not measured* (never observed by TESS) | - | - |
| 01020 (95249565) | 5.332 d | QLP, 2,225 d | 4.5 / 6.1 | yes | 778 |
| 01091 (462737661) | 2.900 d | QLP, 1,116 d | 19.7 / 11.0 | no | (dip 6,330) |
| 00832 (238329483) | 1.459 d | SPOC, 812 d | 2.5 / 2.0 | yes | 201 |

- **Twelve stars, no dip.** Nothing reaches the rule at Gaia's period or the simple fractions tried; the upside-down curve
  does about as well as the real one, which is what noise looks like. The planted fake was found in 10 of 15 measured stars
  (67%, 95% range 42-85%). It was missed on two of the three one-sector stars (01250, 01296), on 01297, and on the two
  stars whose own deep dips swamp the search (01236, 01091). So "no dip" on 01250 and 01296 rules out only dips above about 260
  and 1,540 ppm at Gaia's period.
- **TIC 106734003 (Gaia-TROI-01147), dips at Gaia's period, but not new.** A 4,000 ppm dip every 8.1435 d (Gaia 8.14332 d),
  18 dips in 7 years of QLP data, odd 3,980 vs even 4,220 ppm (1.0 sigma), no dip half a cycle later (100 +- 115 ppm). It is
  on no TOI, CTOI, TCE or TESS-SPOC full-frame list (MAST, fetched 6 Dec 2026, 04:46 UTC), but DIPLO's known-signal check
  finds it on a published TESS candidate list (T16, Roth et al. 2026, 8.1423 d), so Gaia's "unlisted" label only means "not
  on NASA's lists". DIPLO's cheap tests: fails flatness G1_oot (3.77 vs 3) and giant size G3_size (8.7 vs 8), both narrowly.
  Literature look-up: 22 of 22 answered, no paper points at the star. **Unconfirmed signal, already listed elsewhere.**
- **TIC 343804430 (Gaia-TROI-01236), dips at Gaia's period.** An 8,700 ppm dip every 1.7432 d (Gaia 1.74292 d), 104 dips over
  7 years of QLP data; odd 8,680 vs even 8,800 ppm (0.3 sigma), no half-cycle dip (-110 +- 170 ppm). On no TOI, CTOI, TCE or
  full-frame list, not in the TESS Ten Thousand or SuperWASP pair lists or VSX. The literature look-up finds only the TESS Ten
  Thousand input table (a row for each of ~900,000 stars it looked at, not its vetted pair list). DIPLO's cheap tests: fails
  flatness G1_oot strongly (53.8 vs 3: the light curve varies a lot outside the dips) and giant size G3_size (14.5 vs 8).
  A dip this deep on a roughly Sun-sized star (TIC: 1.35 solar radii) means a Jupiter-sized or bigger body, which could be a
  hot Jupiter, a brown dwarf or a small star; the light outside the dips varying this much leans towards a star pair.
  **Unconfirmed signal.** Deep tests were not run, because it failed the cheap tests.
- **TIC 462737661 (Gaia-TROI-01091), does not count.** A 6,800 ppm dip every 2.900 d (Gaia 2.90006 d), but the fold is only 1.8
  times its upside-down copy (19.7 vs 11.0), under the rule's factor of 2, and DIPLO says much of the signal comes from one
  dip (G1_single 0.31 vs 0.3), plus flatness 8.2 and giant size 13.7. Odd/even 1.6 sigma, no half-cycle dip. Recorded as
  *no dip at Gaia's period* under the rule written before the numbers; listed here so the near miss is visible. The
  all-catalogue VizieR look-up for this star failed on both the Harvard and CDS copies (*not measured*).
- **Two strong signals at other periods.** TIC 191489289 (01194) has a large 0.624 d wave that DIPLO ties to the star's spin
  (G1_echo) and that fails flatness (83); it is 1.7% off a third of Gaia's period, so not Gaia's signal. TIC 95249565 (01020)
  has a 7.999 d peak (1.5 times Gaia's period) with a second dip half a cycle later (G1_sec 3.6 sigma); the upside-down fold
  is stronger than the real one at Gaia's period. Neither is a lead.
- **Counts for lead H-0194.** Of 15 measured stars, 2 dip at Gaia's period (13%, 95% range 4-38%). With TTS-0186 to 0198
  (3 of 35 measured stars that are not our own cases), 5 of 50 measured unlisted stars dip (10%, 95% range 4-21%), and every
  one of the five is giant-sized or shows a second dip.

## Hunch
Hunch (not a finding): Gaia's "on no NASA list" label overstates how new these stars are. One of the two dips in this run,
TIC 106734003, is already on a published TESS candidate list (T16, Roth et al. 2026) that NASA's lists do not include. Test:
run DIPLO's known-signal check (`transit.known.for_star`) on all 160 clean unlisted stars (TIC by position, as in
`scripts/s01_tic.py`) and count how many are on a non-NASA list at Gaia's period or a simple ratio. Held up if 8 or more of the
160 (5%) are.

## Suggested test improvements
none

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP of 5 Dec 2026); TIC via MAST; light curves via the shared
cache (NASA SPOC, MIT QLP); NASA lists and TESS-SPOC full-frame reports via MAST; pair lists and VSX via VizieR (Harvard copy
answered). Gaia DR3 star data for the cheap tests: the Heidelberg copy answered 400 (it now serves only DR4), and DIPLO moved
to the ESA archive, which answered. Literature via `tools/literature.py` (ADS and VizieR); the all-catalogue cone for
TIC 462737661 failed on Harvard (connection error, then timeout) and CDS (404). Verdicts run
`2026-12-06_gaia-dr4-troi-unlisted-rows47-62_640689`. Write-up by hand (topic intro drafted with the Platform credit).
