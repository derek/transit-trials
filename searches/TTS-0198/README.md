# TTS-0198: TESS check of twelve more Gaia transit candidates that are on no NASA list (ledger line B28i)

**Result: no planet candidate, one new lead (an unconfirmed signal).** All 12 stars were measured, and 3 dip at Gaia's
period (25%, 95% range 9-53%). One of the three is our own Vetted case Goliath (TIC 93622019, TTC-0023), which Gaia's list
also holds, so the check found the one answer we already knew. One (TIC 87433458) shows a second, shallower dip half a cycle
later, the sign of two stars eclipsing each other: ruled out as a planet candidate. The third, **TIC 210523180**
(Gaia-TROI-01239), dips 0.33% every 4.2739 days in TESS, exactly Gaia's period. It has no second dip and passes the LEO-Vetter
check, but it fails two of DIPLO's cheap tests (the flatness test and the giant-size test) and the star-density test, so it is
recorded as an **unconfirmed signal**, not a candidate. The density failure may come from a wrong star size (see below).

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim like a planet crossing the star (`vari_planetary_transit`); 468 are on
no TOI, CTOI or NASA list. The scouting thread (`ops/astrobot/dr4_scout/`) screened them with a crude rule written once and
not tuned (the "clean" filter in its README). This run takes rows 31-46 of that clean list (G 12.56 to 12.85,
`data/rows31_46.csv`). Four of the 16 (Gaia-TROI-01260, 01084, 01004 in TTS-0192; 01045 in TTS-0191) were already checked, so
12 stars are new (`data/shortlist.csv`). If Gaia's dippers are real, TESS, which stares at the same stars for weeks, should see
the dips at Gaia's period.

## What was done (`scripts/`, `data/`)
Scripts `s01`-`s04` are copies of TTS-0194's; `s05_gates.py`, `s06_lists.py`, `s07_eb.py`, `s08_verdicts.py` and
`s09_deep.py` are new or rewritten for this run.
1. TIC match by position (MAST, 15 arcsec, Gaia G within 0.5 mag): 12 of 12 matched (`data/sample.csv`).
2. Light curves via the shared cache: NASA 2-minute (SPOC) for 4 stars, MIT QLP for 8.
3. DIPLO 0.6.0 periodic search (frozen `periodic_gates_v8` mask, as in TTS-0194), 0.4-15 d, **real and upside down**, plus
   **one planted fake** per star (2,000 ppm, 2.5 h, 3.3 d).
4. A direct fold at Gaia's period and at 1/3, 1/2, 2/3, 3/2, 2 and 3 times it, with Gaia's duration, real and upside down
   (`data/fold.csv`, summary `data/numbers.json`).
5. For the stars that dip (and one strong signal at another period): DIPLO's current cheap tests (`periodic_gates_v9`,
   `data/gates_v9.json`), a hand odd/even and half-cycle check at Gaia's period and twice it (`logs/s07.log`), NASA lists
   (TOI, CTOI, SPOC TCE, TESS-SPOC full-frame reports), the TESS Ten Thousand and SuperWASP eclipsing-pair lists and VSX
   (`data/lists.json`, VizieR Harvard copy), and the literature look-up (`data/literature/`).
6. For the one signal left, DIPLO's deep tests (`deep_tests_v9`, `data/deep_210523180.json`), with TRICERATOPS off.

## What we found (`data/numbers.json`, `data/fold.csv`)
| Star (TIC) | Gaia period | Curve, span | Fold at Gaia period, real / upside down (signal-to-noise) | Planted fake found | TESS limit at Gaia period (ppm) |
| --- | --- | --- | --- | --- | --- |
| 01053 (205067995) | 0.891 d | QLP, 26 d | 3.4 / 2.4 | no | 665 |
| 00982 (248608045) | 0.864 d | SPOC, 785 d | 2.4 / 2.0 | yes | 244 |
| **00026 (93622019, Goliath)** | 2.124 d | QLP, 2,527 d | **86.8 / 17.3** | yes | (dip 7,590 ppm) |
| 01268 (76135258) | 1.170 d | QLP, 1,494 d | 2.6 / 1.4 | yes | 354 |
| 00887 (28170954) | 4.356 d | SPOC, 761 d | 2.9 / 2.7 | yes | 515 |
| 00898 (374467123) | 0.818 d | QLP, 763 d | 2.2 / 1.8 | no | 673 |
| 00971 (296322089) | 0.557 d | QLP, 1,901 d | 1.7 / 0.4 | yes | 110 |
| 00920 (177395232) | 0.710 d | QLP, 1,844 d | 3.5 / 2.5 | yes | 464 |
| 00890 (332393131) | 1.119 d | SPOC, 1,496 d | 1.9 / 1.5 | yes | 174 |
| **00023 (87433458)** | 1.616 d | QLP, 2,552 d | **31.1 / 10.5** | no | (dip 6,520 ppm) |
| 01110 (144499511) | 3.155 d | SPOC, 789 d | 2.8 / 2.8 | yes | 339 |
| **01239 (210523180)** | 4.274 d | QLP, 2,551 d | **22.9 / 7.6** | yes | (dip 3,490 ppm) |

- **Nine stars, no dip.** Nothing reaches 5 signal-to-noise at Gaia's period or the simple fractions tried, and the upside-down
  curve does about as well as the real one, which is what noise looks like. The planted fake was found in 9 of 12 stars (75%,
  95% range 47-91%). It was missed on 01053 (one 26-day sector) and on 00898 and 00023, so "no dip" on 01053 only rules out dips
  above about 670 ppm.
- **Goliath (TIC 93622019), the known answer.** Gaia lists our Vetted case at 2.12386 d, and TESS dips there at 7,590 ppm
  (signal-to-noise 87, upside down 17). The method finds what it should. On this run's QLP curve DIPLO's v9 cheap tests stop
  it at the flatness test (G1_oot 37.5 vs 3) and the giant-size test (13.9 vs 8). Goliath's tier does not change here; this is
  the long-known flatness weakness (ledger findings, DIPLO roadmap 0.8).
- **TIC 87433458 (Gaia-TROI-00023), ruled out as a planet candidate.** A 9,600 ppm, 2.8 h dip every 1.6155 d in 64 events.
  DIPLO measures a second dip half a cycle later of 1,220 +- 180 ppm (G1_sec, 6.8 sigma), far too deep for light reflected
  by a planet, so this is most likely an eclipsing pair. It is also giant-sized (G3_size 16.9 vs 8). The hand fold
  (`logs/s07.log`, a different cleaning) saw no half-cycle dip (0 +- 220 ppm) and no odd/even difference: the two methods
  disagree, and DIPLO's test is the one that counts. Not in the TESS Ten Thousand or SuperWASP pair lists; VSX lists it only
  as Gaia DR3's own transit candidate (type EP, 1.61572 d), and the Gaia DR4 transit paper (arXiv 2612.03385) lists it. A
  G 18.3 eclipsing pair 3.7 arcsec away (Gaia DR3 5836096158575285888, 0.393 d) has a different period.
- **TIC 205067995 (Gaia-TROI-01053), a signal at a different period.** One QLP sector shows a strong 6,700 ppm dip every
  2.348 d (search score 67), not at Gaia's 0.891 d or a simple fraction of it. One sector only (fails the two-seasons test),
  giant-sized on this 2.0-solar-radius star; odd/even 7,020 vs 7,890 ppm (1.6 sigma). The star is listed in two wide-binary
  catalogues. Unconfirmed signal, information only; it needs more TESS sectors.
- **TIC 210523180 (Gaia-TROI-01239), the lead.** A 3,300 ppm, 3.1 h dip every 4.27383 d in 30 events over 7 years of QLP data,
  exactly Gaia's period (Gaia: 7.9 mmag, 11 dips). Odd 3,730 vs even 3,120 ppm (2.7 sigma in DIPLO, 1.3 in the hand fold), no
  half-cycle dip (-80 +- 120 ppm), no dip at a quarter cycle of twice the period. Not on any TOI, CTOI, TCE or TESS-SPOC
  full-frame list (fetched 5 Dec 2026, 21:51 UTC), not in the pair lists or VSX; the literature look-up (22 of 22 answered)
  finds only a PLATO population table. DIPLO's results:
  - cheap tests (v9): fails flatness G1_oot (4.13 vs 3; red-noise version 2.95) and giant size G3_size (10.3 vs 8);
  - LEO-Vetter: pass (no false-alarm or false-positive flag); held-out halves: each half finds the dips in the other
    (S/N 10.9, depth ratio 1.04; recorded only); dip-shape test: a large body is ruled out (pass);
  - star density: **fail** (the dip says 0.79 times the Sun's density, the star 2.49). But DIPLO's own star size is 0.91 solar
    radii, from Gaia G with dust ignored at 729 pc, while Gaia FLAME and the TIC both give 1.62 (DIPLO flags the 44% gap
    itself, and a 1,290 K gap between the TIC and Gaia temperatures). With 1.62 solar radii and 1.91 solar masses the star's
    density is about 0.45, inside the 0.40-1.34 the dip allows. The test still counts as failed: we do not change a result
    after seeing it;
  - pixel host test: **unmeasured** (Gaia ESA archive 503, Heidelberg copy 400; both tried by DIPLO);
  - TRICERATOPS: **unmeasured** (about 70 minutes, does not fit the hour; queued).

  If the dip is on this star, it is about the size of Jupiter (DIPLO's fit: radius ratio 0.058, about 10 Earth radii with
  1.62 solar radii). A hot, roughly 6,700-8,000 K star with a Jupiter-sized companion on a 4.3-day orbit would be a hot
  Jupiter, a brown dwarf or a small star; the dip cannot tell those apart. **Tier: Unconfirmed signal** (when in doubt,
  downgrade). No case folder: it did not pass the vetting tests.
- **Counts for the lead H-0194.** Of the 11 stars here that are not our own case, 2 dip at Gaia's period (18%, 95% range
  5-48%): one probable eclipsing pair, one unconfirmed signal. With TTS-0186 to 0194 (1 dip, an eclipsing pair, in 24 measured
  stars), 3 of 35 measured unlisted stars dip, and 2 of the 3 show a second dip.

## Hunch
Hunch (not a finding): Gaia and TESS agree on TIC 210523180's period to 0.0001 days, two instruments years apart, so the dip is
probably real and on or near this star; the open question is what makes it. The Gaia dip (7.9 mmag) is more than twice the
TESS dip (3.3 ppt), which would fit TESS's large pixels mixing in light from neighbours. Test: the pixel host test when a Gaia
archive answers, and TRICERATOPS. Held up if the pixel test puts the dip on the target and the TESS depth corrected for
neighbour light (TIC contamination ratio) comes within 30% of Gaia's depth.

## Suggested test improvements
- **Star density test uses a dust-free size for distant stars (hunch, 1 star).** For TIC 210523180 at 729 pc DIPLO computes
  the star's radius from Gaia G and a temperature-based correction with dust ignored and gets 0.91 solar radii, against 1.62
  from Gaia FLAME and the TIC; the density test then fails (4.2 sigma) where the TIC size would pass. One star, so the cost of
  a fix (using Gaia FLAME or correcting for dust when the two disagree by more than DIPLO's own flag) is not measured; no
  upside-down signal reached the deep tests here, so the false-alarm cost is not measured either.
- (adds to the existing G1_oot finding, no new line) Our Vetted case Goliath fails G1_oot (37.5 vs 3) on its 7-year QLP curve
  under `periodic_gates_v9`, and so does the new 4.27 d signal (4.13).

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP of 5 Dec 2026); TIC via MAST; light curves via the shared
cache (NASA SPOC, MIT QLP); NASA lists and TESS-SPOC full-frame reports via MAST; pair lists and VSX via VizieR (Harvard copy
answered). Gaia DR3 star data for the deep tests: the ESA archive answered 503 (down), the Heidelberg copy answered; the pixel
test's Gaia cone failed on both, so it is unmeasured. TRICERATOPS not run (time). Verdicts run
`2026-12-05_gaia-dr4-troi-unlisted-rows31-46_bd2e8a`. Write-up by hand (no Platform key use this run).
