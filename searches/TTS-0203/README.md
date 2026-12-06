# TTS-0203: TESS check of fourteen more Gaia transit candidates that are on no NASA list (ledger line B28l)

**Result: no planet candidate, one giant-sized lead.** Of 14 stars, 13 have TESS light curves and 2 dip at Gaia's period
(2 of 13, 95% range 4-42%). One, TIC 323979120 (2.13 days), is already on a published TESS candidate list (Roth et al. 2026,
"T16"), so it is not new. The other, **TIC 41203815** (Gaia-TROI-00948, 11.84 days, about a 1.4% dip), is on no list we could
check and passes every one of DIPLO's cheap tests except size: the dip means a body about 1.4 times Jupiter's size, which
could be a large planet, a brown dwarf or a small star. It also sits 8 arcseconds from an equally bright pulsating star that
TESS cannot separate from it. It stays an **unconfirmed signal**, with a pixel test and a false-positive estimate queued.
The other 11 show no dip at Gaia's period; one star was never observed by TESS.

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim like a planet crossing the star (`vari_planetary_transit`); 468 are on
no TOI, CTOI or NASA list. The scouting thread (`ops/astrobot/dr4_scout/`) screened them with a crude rule written once and
not tuned (the "clean" filter in its README), which leaves 160. This run takes rows 79-94 of that list sorted by brightness
(Gaia G 13.39 to 13.79, `data/rows79_94.csv`; `scripts/s00_rows.py` rebuilds the list and checks that rows 63-78 match
TTS-0201 exactly). Two of the 16 (Gaia-TROI-00030 and 00929) were already checked in TTS-0192, which leaves 14
(`data/shortlist.csv`). If Gaia's dippers are real, TESS, which stares at the same stars for weeks, should see the dips at
Gaia's period.

## What was done (`scripts/`, `data/`)
Scripts are copies of TTS-0201's with this run's rows and star lists, DIPLO 0.8.0 (the version now pinned) and its current
cheap tests (`periodic_gates_v10`, frozen, unchanged).
1. TIC match by position (15 arcsec, Gaia G within 0.5 mag): 14 of 14 matched (`data/sample.csv`). The TIC (version 8.2) was
   read from VizieR's Harvard copy (`IV/39/tic82`) as in TTS-0201's scripts; it is the same release MAST serves, and MAST's
   catalogue service answered this time too. TIC 459528484 (Gaia-TROI-01087) has no TESS sector at all (MAST TESScut).
2. Light curves via the shared cache: NASA 2-minute (SPOC) for 2 stars, MIT QLP for 11.
3. DIPLO periodic search (frozen `periodic_gates_v8` mask, as in TTS-0200 and 0201), 0.4-15 d, **real and upside down**, plus
   **one planted fake** per star (2,000 ppm, 2.5 h, 3.3 d) (`data/search.jsonl`).
4. A direct fold at Gaia's period and at 1/3, 1/2, 2/3, 3/2, 2 and 3 times it, with Gaia's duration, real and upside down
   (`data/fold.csv`, summary `data/numbers.json`). The rule for "dips at Gaia's period", unchanged since TTS-0198: fold
   signal-to-noise at least 7 and more than twice the upside-down fold.
5. For the 2 stars that dip and 4 strong signals elsewhere: DIPLO's cheap tests (`periodic_gates_v10`, `data/gates_v10.json`),
   a hand odd/even and half-cycle check (`logs/s07.log`), NASA's and other published lists (`transit.known`: TOI and CTOI
   lists of 5 Dec, SPOC TCEs, T16, NASA archive; **NASA's TESS-SPOC full-frame detection reports, read at MAST**), the TESS
   Ten Thousand and SuperWASP eclipsing-pair lists and VSX (`data/lists.json`, VizieR Harvard copy), and the literature
   look-up for the two that dip (`data/literature/`).

## What we found (`data/numbers.json`, `data/fold.csv`)
| Gaia candidate (TIC) | Gaia period | Curve, span | Fold at Gaia period, real / upside down (S/N) | Planted fake found | TESS depth at Gaia period (ppm) |
| --- | --- | --- | --- | --- | --- |
| 01087 (459528484) | 2.716 d | never observed by TESS | not measured | not measured | not measured |
| **00948 (41203815)** | 11.843 d | QLP, 1,850 d | **14.0 / 3.6** | no | (dip 8,917) |
| 01044 (14277809) | 6.672 d | SPOC, 762 d | 2.5 / 2.8 | yes | 581 |
| 01133 (300574106) | 2.247 d | QLP, 2,527 d | 2.9 / 5.3 | no | 1,073 |
| 01198 (56786749) | 3.082 d | QLP, 2,229 d | 3.1 / 3.9 | no | 914 |
| 00872 (166594603) | 1.149 d | SPOC, 27 d | 2.5 / 1.9 | no | 676 |
| 01246 (223789797) | 4.340 d | QLP, 2,548 d | 3.1 / 3.3 | no | 2,861 |
| 01155 (76845107) | 4.492 d | QLP, 2,552 d | 4.1 / 2.5 | yes | 1,009 |
| 01061 (749671) | 1.022 d | QLP, 763 d | 3.7 / 1.4 | no | 1,487 |
| 00963 (157523685) | 5.149 d | QLP, 1,850 d | 3.1 / 3.7 | no | 438 |
| **01116 (323979120)** | 2.125 d | QLP, 2,257 d | **51.0 / 3.5** | no | (dip 11,410) |
| 00849 (192473123) | 0.610 d | QLP, 1,844 d | 3.3 / 2.4 | yes | 938 |
| 00838 (65202886) | 1.624 d | QLP, 1,871 d | 1.6 / 1.7 | no | 436 |
| 00834 (186621049) | 2.179 d | QLP, 1,844 d | 1.7 / 1.6 | no | 6,825 |

- **Eleven stars, no dip at Gaia's period.** The planted fake was found in only 3 of 13 stars (23%, 95% range 8-50%), lower
  than in TTS-0200 (10 of 15) and TTS-0201 (8 of 16). These stars are fainter (G 13.4-13.8), most have only MIT QLP data, and
  several have strong variability of their own, so "no dip" on them only rules out dips above the depth in the last column.
  This makes the slice a weak negative.
- **TIC 41203815 (Gaia-TROI-00948), dips at Gaia's period: the lead.** A dip of about 1.4% (odd cycles 13,900 +- 1,150, even
  14,400 +- 800 ppm, 0.3 sigma apart) every 11.8405 d (Gaia 11.8427 d), 11 dips in 5 years of QLP data, about 3.9 hours long;
  no dip half a cycle later (150 +- 590 ppm). The star is an F-type star (6,200 K) 1.16 times the Sun's size, so the dip means
  a body about 1.4 times Jupiter's size (DIPLO: 15.7 Earth radii). In DIPLO's cheap tests (`periodic_gates_v10`) it passes
  every test (odd/even, second dip, flatness, rotation, upside-down copy, seasons, duration) **except giant size** (`G3_size`
  15.7 vs 8). DIPLO also marks the peak as a copy (`dup_of`) of a stronger 0.40-day wave in the same light curve, which also
  shows upside down (it is a pulsation, not dips), so by the runbook it is not a candidate.
  Two cautions: (1) an **equally bright star 8 arcseconds away** (Gaia DR3 2045757832953819008, G 13.44) is a known
  pulsating star in VSX (delta Scuti / gamma Doradus type); TESS's pixels are 21 arcseconds wide, so TESS sees both stars
  blended, and the 0.40-day wave very likely comes from it. Gaia, which separates the two, saw the dip on our target (19 mmag,
  12 dips), which points to the target, but no pixel test was run. (2) Giant-sized dips around F stars are often small stars,
  not planets. On no TOI, CTOI, TCE or T16 list; **no NASA TESS-SPOC full-frame detection report** for the star (MAST,
  07:47 UTC); not in the TESS Ten Thousand or SuperWASP pair lists; VSX lists only the neighbour; the literature look-up
  finds no paper pointing at the star (SIMBAD not reached, below). Pixel test and TRICERATOPS **not measured** (over the time
  box; never a pass). **Unconfirmed signal (giant-sized lead), follow-up queued.**
- **TIC 323979120 (Gaia-TROI-01116), dips at Gaia's period, but not new.** A 0.9% dip every 2.1254 d (Gaia 2.12535 d), 77 dips;
  odd 8,850 vs even 8,470 ppm (0.8 sigma), no half-cycle dip (155 +- 244 ppm). DIPLO's known-signal check finds it on the T16
  list (Roth et al. 2026, 2.1251 d). Fails the second-dip test (`G1_sec` 3.3 sigma vs 3) and giant size (`G3_size` 17.2 vs 8).
  VSX lists the star as a pulsator (Gaia DR3 class); the literature look-up finds only survey tables (the TESS Ten Thousand
  input table, a metal-poor star list). **Unconfirmed signal, already listed elsewhere.** This is the third star from this
  Gaia list found on T16 (after TIC 106734003 in TTS-0200 and TIC 63526031 in TTS-0201).
- **Four strong signals elsewhere, none counted.** TIC 300574106 (01133): DIPLO's search finds Gaia's period (2.2465 d) but a
  box fold with Gaia's duration is weak (2.9 vs 5.3 upside down), which fits a smooth star wave rather than dips; giant size.
  TIC 76845107 (01155): 6.738 d, 1.5 times Gaia's period, but the same period shows in the upside-down copy, so variability.
  TIC 186621049 (00834): 6.457 d near 3 times Gaia's period, from a single season, fails flatness and number of dips.
  TIC 749671 (01061): 2.296 d, not a simple ratio, fails flatness and size. None is a lead.
- **Counts for lead H-0194.** 2 of 13 measured stars dip at Gaia's period (95% range 4-42%). Adding TTS-0201's running count
  (8 of 66) gives 10 of 79 measured unlisted stars (13%, 95% range 7-22%); every one of the ten is giant-sized, shows signs
  of a star pair, or is already on another list.

## Hunch
Hunch, not a finding: TIC 41203815's 11.84-day dip is probably on the target star, not on its equally bright pulsating
neighbour 8 arcseconds away, because Gaia separates the two stars and recorded the dip (19 mmag, 12 dips, `data/rows79_94.csv`)
on the target, while TESS's 1.4% dip is smaller than Gaia's 1.75%, as expected if the neighbour's light dilutes it. A TESS
pixel test and the two stars' Gaia epoch brightness folded at 11.84 days would test it (ledger lead H-0203).

## Suggested test improvements
none (DIPLO's `dup_of` link from the 11.84-day dip to a 0.40-day pulsation is seen on one star only, and it would only rescue
this run's own signal, so it is not a suggestion.)

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP of 5 Dec 2026). TIC 8.2 from VizieR's Harvard copy
(`IV/39/tic82`); TESS sectors from MAST TESScut; light curves via the shared cache (NASA SPOC, MIT QLP); TOI, CTOI, TCE, T16
and NASA archive lists from DIPLO's saved copies (TOI and CTOI fetched 5 Dec 2026 15:47 UTC, T16 26 Nov, TCE file 26 Nov);
NASA's TESS-SPOC full-frame reports from MAST (6 Dec 07:47 UTC). Pair lists, VSX and the neighbour check via VizieR (Harvard
copy). Literature via `tools/literature.py` through `scripts/lit_wrap.py` (copied from TTS-0202): **SIMBAD was not reached**
(the Harvard copy timed out, the Strasbourg copy answered HTTP 404, 6 Dec ~07:55 UTC), so SIMBAD names and references are
*not measured*; ADS and VizieR answered (20 of 22 look-ups). Verdicts run `2026-12-06_gaia-dr4-troi-unlisted-rows79-94_cdacca`.
DIPLO 0.8.0 installed in a fresh virtual environment. Topic intro drafted with the Platform credit; this README written by
hand to stay in the time box.
