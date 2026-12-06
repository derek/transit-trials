# TTS-0201: TESS check of sixteen more Gaia transit candidates that are on no NASA list (ledger line B28k)

**Result: no planet candidate.** All 16 stars have TESS light curves and 3 dip at Gaia's period (19%, 95% range 7-43%).
All three dips are giant-sized and all three fail DIPLO's cheap tests, so they are **unconfirmed signals**, not candidates.
One of them, TIC 63526031 (4.01 days), is already on a published TESS candidate list (Roth et al. 2026, "T16"), so it is
not new. The other two, **TIC 263104481** (5.43 days, about a 2% dip) and **TIC 332154665** (3.95 days, about 1%), are on no
list we could check, but both look more like pairs of stars than planets. The other 13 show no dip at Gaia's period.

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim like a planet crossing the star (`vari_planetary_transit`); 468 are on
no TOI, CTOI or NASA list. The scouting thread (`ops/astrobot/dr4_scout/`) screened them with a crude rule written once and
not tuned (the "clean" filter in its README), which leaves 160. This run takes rows 63-78 of that list sorted by brightness
(Gaia G 13.04 to 13.36, `data/rows63_78.csv`; `scripts/s00_rows.py` rebuilds the list and checks that rows 47-62 match
TTS-0200 exactly). None of the 16 was in an earlier search folder (`data/shortlist.csv`). If Gaia's dippers are real, TESS,
which stares at the same stars for weeks, should see the dips at Gaia's period.

## What was done (`scripts/`, `data/`)
Scripts are copies of TTS-0200's, with two changes forced by an outage (below) and this run's star lists in `s06` and `s08`.
1. TIC match by position (15 arcsec, Gaia G within 0.5 mag): 16 of 16 matched, all observed by TESS (`data/sample.csv`).
   **MAST's catalogue service did not answer** (6 Dec 2026, about 05:45-06:30 UTC: the TIC cone and TIC-by-id calls hung
   with no reply in 40 s; MAST's TESScut sector service did answer). Following the rule to use another copy of the same
   data, the TIC (version 8.2, the same release MAST serves) was read from **VizieR's Harvard copy** (`IV/39/tic82`,
   `scripts/tic_vizier.py`), for the match and for the star sizes the tests use. Nothing from it was written to the shared cache.
2. Light curves via the shared cache: NASA 2-minute (SPOC) for 4 stars, MIT QLP for 12.
3. DIPLO 0.7.2 periodic search (frozen `periodic_gates_v8` mask, as in TTS-0200), 0.4-15 d, **real and upside down**, plus
   **one planted fake** per star (2,000 ppm, 2.5 h, 3.3 d) (`data/search.jsonl`).
4. A direct fold at Gaia's period and at 1/3, 1/2, 2/3, 3/2, 2 and 3 times it, with Gaia's duration, real and upside down
   (`data/fold.csv`, summary `data/numbers.json`). The rule for "dips at Gaia's period", unchanged from TTS-0198 and 0200:
   fold signal-to-noise at least 7 and more than twice the upside-down fold.
5. For the 3 stars that dip and 4 strong signals at other periods: DIPLO's cheap tests (`periodic_gates_v9`, unchanged,
   `data/gates_v9.json`), a hand odd/even and half-cycle check (`logs/s07.log`), NASA and other published lists
   (`transit.known`: TOI and CTOI lists of 5 Dec, SPOC TCEs, T16, NASA archive), the TESS Ten Thousand and SuperWASP
   eclipsing-pair lists and VSX (`data/lists.json`, VizieR Harvard copy), and the literature look-up for the three that dip
   (`data/literature/`). **NASA's full-frame (TESS-SPOC) detection reports are *not measured*:** that look-up goes through the
   same MAST service that was down, and no other copy was found within the time box.

## What we found (`data/numbers.json`, `data/fold.csv`)
| Gaia candidate (TIC) | Gaia period | Curve, span | Fold at Gaia period, real / upside down (S/N) | Planted fake found | TESS depth at Gaia period (ppm) |
| --- | --- | --- | --- | --- | --- |
| 01010 (445266947) | 1.374 d | QLP, 2,221 d | 2.0 / 2.7 | no | 321 |
| **00905 (263104481)** | 5.432 d | QLP, 1,850 d | **33.2 / 6.4** | no | (dip 15,958) |
| **01301 (63526031)** | 4.012 d | QLP, 2,547 d | **15.8 / 4.7** | no | (dip 3,854) |
| 00911 (116868402) | 14.140 d | QLP, 761 d | 6.3 / 4.9 | yes | 2,392 |
| 01235 (402792725) | 4.086 d | QLP, 2,551 d | 2.7 / 4.1 | yes | 619 |
| 00951 (137218153) | 2.224 d | QLP, 1,876 d | 2.7 / 1.5 | yes | 295 |
| 00981 (394089227) | 9.069 d | SPOC, 1,060 d | 3.9 / 3.2 | yes | 489 |
| **00845 (332154665)** | 3.949 d | QLP, 1,844 d | **34.4 / 9.9** | no | (dip 9,137) |
| 01242 (291291031) | 2.142 d | QLP, 2,551 d | 2.4 / 1.7 | yes | 369 |
| 01093 (285060655) | 2.545 d | SPOC, 759 d | 1.1 / 2.5 | no | 705 |
| 00871 (18913254) | 0.620 d | QLP, 785 d | 2.5 / 1.2 | yes | 300 |
| 00892 (89036815) | 2.017 d | SPOC, 785 d | 3.8 / 2.5 | yes | 434 |
| 01302 (253838865) | 3.080 d | QLP, 754 d | 2.5 / 2.7 | no | 1,505 |
| 01025 (268778755) | 5.048 d | QLP, 2,197 d | 2.3 / 4.4 | no | 4,530 |
| 00873 (241192452) | 1.573 d | SPOC, 766 d | 2.9 / 2.3 | yes | 567 |
| 01068 (404087162) | 2.753 d | QLP, 27 d | 2.6 / 2.5 | no | 1,376 |

- **Thirteen stars, no dip at Gaia's period.** The planted fake was found in 8 of 16 stars (50%, 95% range 28-72%), lower
  than in TTS-0200 (10 of 15). It was missed on the three stars that dip (their own deep dips swamp the search), on the four
  stars with strong signals at other periods (below), on TIC 445266947 and on TIC 404087162, which has only 27 days of
  data. So "no dip" on those stars only rules out dips above the depth in the last column.
- **TIC 263104481 (Gaia-TROI-00905), dips at Gaia's period.** A dip of about 2% (odd cycles 19,900, even 20,200 ppm, 0.3 sigma)
  every 5.4330 d (Gaia 5.43242 d), 16 dips in 5 years of QLP data. A dip this deep on a star 1.45 times the Sun's size means a
  body about twice Jupiter's size: too big for a planet, so most likely a small star. DIPLO's cheap tests: second dip half a
  cycle later 4.7 sigma (`G1_sec`; the hand check gives 720 +- 540 ppm, 1.3 sigma) and giant size (`G3_size` 21 vs 8). On no
  TOI, CTOI, TCE or T16 list, not in the TESS Ten Thousand or SuperWASP pair lists or VSX; literature: no paper points at the
  star. **Unconfirmed signal, probably an eclipsing pair.**
- **TIC 63526031 (Gaia-TROI-01301), dips at Gaia's period, but not new.** A 3,900 ppm dip every 4.0125 d (Gaia 4.01236 d),
  28 dips over 7 years; odd 3,730 vs even 4,100 ppm (0.7 sigma), no half-cycle dip (110 +- 250 ppm). DIPLO's known-signal
  check finds it on the T16 list (Roth et al. 2026, 4.0158 d), so "on no NASA list" does not mean unlisted. Fails flatness
  (`G1_oot` 4.56 vs 3) and giant size (`G3_size` 11.3 vs 8). Literature: no paper points at the star.
  **Unconfirmed signal, already listed elsewhere.**
- **TIC 332154665 (Gaia-TROI-00845), dips at Gaia's period.** A dip of about 1% every 3.9486 d (Gaia 3.94851 d), 17 dips; odd
  9,060 vs even 10,510 ppm (2.4 sigma, a hint that alternate dips differ, which pairs of stars do), no half-cycle dip
  (250 +- 290 ppm). Fails flatness (`G1_oot` 7.6 vs 3) and giant size (`G3_size` 16.7 vs 8). On no list we could check;
  the literature look-up finds only survey tables (the TESS Ten Thousand input table and a LAMOST binary-probability
  table that lists every star it observed), not a paper about this star. **Unconfirmed signal.**
- **Four strong signals at other periods, none Gaia's.** TIC 402792725 (01235) has a strong 2.7475 d signal, 0.9% off two
  thirds of Gaia's period; over 7 years that difference smears the fold, which finds nothing at 2/3 of Gaia's period. TIC
  268778755 (01025, 2.924 d), TIC 253838865 (01302, 2.488 d) and TIC 285060655 (01093, 1.077 d, large star variability) are
  not simple ratios of Gaia's period. All four fail flatness and giant size. None is a lead.
- **Counts for lead H-0194.** 3 of 16 stars dip at Gaia's period (19%, 95% range 7-43%). With TTS-0186 to 0200 (5 of 50),
  8 of 66 measured unlisted stars dip (12%, 95% range 6-22%), and every one of the eight is giant-sized, shows signs of a
  star pair, or is already on another list.

## Hunch
Hunch: none this run. (TIC 63526031 is a second star from this list found on the T16 list; it adds to the open lead
H-0200 rather than making a new one.)

## Suggested test improvements
none

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP of 5 Dec 2026). TIC 8.2 from VizieR's Harvard copy
(`IV/39/tic82`) because MAST's catalogue service hung; TESS sectors from MAST TESScut; light curves via the shared cache
(NASA SPOC, MIT QLP); TOI, CTOI, TCE, T16 and NASA archive lists from DIPLO's saved copies (TOI and CTOI fetched 5 Dec 2026
15:47 UTC); NASA's TESS-SPOC full-frame reports *not measured* (MAST down). Pair lists and VSX via VizieR (Harvard copy).
Gaia DR3 star data for the cheap tests: the Heidelberg copy answered 400 (it now serves only DR4) and DIPLO moved to ESA's
archive, which answered. Literature via `tools/literature.py`. Verdicts run
`2026-12-06_gaia-dr4-troi-unlisted-rows63-78_ec415f`. DIPLO 0.7.2 installed in a fresh virtual environment (the system pip
could not build three old packages). Topic intro drafted with the Platform credit; this README written by hand to stay in
the time box.
