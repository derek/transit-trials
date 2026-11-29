# TTS-0073: Follow-up of the 14 triple-star leads from TTS-0071

**Result: for 3 of the 14 stars the eclipses run early and late in step with the orbit Gaia DR3 measured for
the star, and the pixel test puts the eclipses on that star: three close eclipsing pairs carried round a third
body. TIC 54041318 (Tandem, TTC-0029) is Vetted. TIC 324115214 (Pendulum, TTC-0030) and TIC 399694500 (Cinder,
TTC-0031) passed only after a fix to the timing step made after seeing the first run, so they stay unconfirmed
signals until Gaia DR4 (2 Dec 2026) checks them. For 1 star (TIC 464413844, a catalogued spotted star) the dips
do not follow its Gaia orbit. The other 10 stay leads.** No planet candidate is involved; nothing was sent
outside the project.

## The idea in plain words
Each of these 14 stars has two things: eclipses in TESS (a close pair of stars passing in front of each other
every 0.4 to 11 days) and an orbit from Gaia DR3 (the star swinging round a partner every 170 to 960 days).
If the eclipsing pair really belongs to that Gaia orbit, it is carried nearer to us and farther away as it goes
round, and its eclipses arrive a few minutes late on the far side and early on the near side, because the light
has further to travel. Gaia's orbit says exactly when the star is on which side and how big the swing should
be. So we fix Gaia's period, shape and timing and let only the size of the swing float (`c`). `c` near 0: the
eclipses ignore Gaia's orbit (for example, a background pair in the same pixels). A size of order 1: the
eclipses ride on Gaia's orbit, which proves a third body. This is a test with a pre-set answer from an
independent instrument, not a search for any wobble.

## Steps (scripts/, run in this order)
1. `s01_gaia.py`: Gaia DR3 orbit rows with all elements (`nss_two_body_orbit`, Heidelberg Gaia TAP through
   lccache), Gaia variability and eclipsing-binary tables (no entry for any of the 14), and the Czavalinga et
   al. 2023 table of Gaia orbits of known eclipsing pairs (J/A+A/670/A75, matched by Gaia DR3 id): no match.
   DR3 ids from `lc.gaia_for_tic` (checked against the TTS-0071 sample).
2. `run_all.sh`: for every star
   - `s02_timing.py`: light curves (TESS-SPOC full-frame and SPOC 2-minute through lccache; for sectors with
     neither, our own aperture photometry of cached TESScut cut-outs); period check (`etv.period_check`, code
     imported from `searches/TTS-0060/scripts/etv2.py`); period refined on the whole baseline; every main and
     second eclipse timed; the Gaia test (`scripts/orbit.py` turns Gaia's elements into the predicted delay;
     errors scaled to chi2r = 1); noise ceiling (the star's own eclipse planted at up to 12 quiet phases, timed
     the same way) and injection (the same fakes planted with the Gaia delay, `c` = 1).
   - `s03_pixels.py`: the toolkit's pixel test (`tools/transit/pixels.run`, unchanged, frozen `deep_tests_v6`).
   - `tools/literature.py`: the scripted literature look-up; every hit read by hand.
3. `s04_sign_check.py`: the same timing code on four published triples with spectroscopic Gaia orbits
   (Czavalinga et al. 2023 table 1, TIC-named SB1/AstroSpectroSB1 rows), to check the sign convention.
4. `s05_figures.py` (figures/oc_<TIC>.png), `s06_leave_one_out.py` (each observing season left out in turn),
   `s07_summary.py` (data/results.csv, numbers.json, verdict rows with `--record`), `s08_survivors.py`
   (data/survivors.json: ephemerides and the numbers behind the DR4 predictions), `s09_case_reports.py`.

**Rule** (written before any star was judged except where noted): the eclipses follow Gaia's orbit if `|c|` is
more than 5 times the largest fake and more than 5 sigma, the planted `c` = 1 comes back within 0.3, and at
least 5 TESS sectors were timed. `|c|` < 3 sigma with 3 sigma < 0.5: not on Gaia's orbit. Anything else:
undecided. Planted delay not recovered, or fewer than 3 fakes: not measured.

**Changes made after seeing results** (also in docs/MOTIVATED_BY.md):
- After the first star (TIC 54041318, 3 SPOC sectors, `c` = 1.53 ± 0.18, fakes up to 0.26: a pass under the
  first rule): added "at least 5 sectors", because with 3 sectors the zero point, period and `c` can bend any
  three points into a fit. Stricter, not looser. Then added our own TESScut photometry for sectors with no SPOC
  light curve (TIC 54041318 has 7 sectors of images, 3 of light curves).
- After the first full run: two data-handling bugs, fixed for every star and every fake alike, no cutoff
  changed. The search period drifted by more than an eclipse width over 2-8 years (now refined on the whole
  baseline first), and `etv2.local_norm` asked for 20 points beside each eclipse, which 10- and 30-minute
  images cannot give, so every 2018-2022 full-frame sector had been silently dropped. TIC 324115214 and
  399694500 passed only after this fix (before: `c` +0.12 ± 0.18 from 3 sectors, undecided; -2.03 ± 0.99 from
  2 sectors, not measured), so they are held at "unconfirmed signal" until Gaia DR4.

## Results (data/results.csv)
`c` is the fitted size of Gaia's predicted delay; "fakes" is the largest `c` from the star's own planted
eclipses; "planted 1" is what came back when the Gaia delay was planted.

| TIC | Gaia DR3 orbit | Eclipse period, d (check) | Depth | Sectors timed | c | Fakes | Planted 1 | Pixels | Class |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 54041318 | Orbital 288 d | 2.0980 (doubled) | 5.33% | 7/7 | +1.16 ± 0.03 | 0.07 | 1.01 | on target | **follows Gaia's orbit: Tandem, TTC-0029** |
| 324115214 | AstroSpectroSB1 261 d | 1.1231 (doubled) | 3.35% | 7/7 | -0.45 ± 0.04 | 0.07 | 0.97 | on target | **follows Gaia's orbit: Pendulum, TTC-0030** (held until DR4) |
| 399694500 | Orbital 612 d | 0.9443 | 2.10% | 6/6 | -1.32 ± 0.07 | 0.13 | 0.95 | on target | **follows Gaia's orbit: Cinder, TTC-0031** (held until DR4) |
| 304862653 | AstroSpectroSB1 943 d | 0.4003 (halved) | 3.45% | 9/9 | -1.02 ± 0.01 | 0.22 | 0.94 | on target | undecided: 4.6 times the fakes, rule 5 (closest miss) |
| 229078864 | Orbital 569 d | 0.9686 | 0.72% | 7/7 | -0.95 ± 0.14 | 0.38 | 0.88 | on target | undecided: 2.5 times the fakes; season-to-season -2.2 to -3.0 |
| 244094648 | Orbital 526 d | 0.4616 (halved) | 1.06% | 2/2 | +1.30 ± 0.28 | 0.72 | 1.01 | on target | undecided: 2 sectors |
| 233938738 | SB1 695 d | 5.5896 | 0.66% | 10/10 | +0.13 ± 0.25 | 0.13 | 1.02 | on target | undecided; `c` = 1 (expected for a speed orbit) is 3.5 sigma off: possibly a pair not on Gaia's orbit |
| 79317673 | Orbital 294 d | 6.1737 | 0.66% | 3/6 | +7.4 ± 2.1 | 0.38 | 0.89 | on target | undecided: 6 eclipses timed |
| 242946328 | Orbital 763 d | 3.0363 | 2.27% | 6/6 | -5.9 ± 4.1 | 1.45 | 0.86 | on target | undecided: the sectors span too little of the orbit (predicted swing 0.5 min) |
| 282528287 | SB1 241 d | 5.1303 | 1.89% | 2/3 | +13 ± 11 | 0.55 | 1.10 | on target | undecided: 9 eclipses; a G 12.9 star sits 4.5" away |
| 368951522 | SB1 170 d | 1.5554 | 0.66% | 5/5 | -1.3 ± 0.8 | 0.74 | 1.71 | on target | not measured: planted delay not recovered |
| 307438724 | Orbital 198 d | 11.1250 | 0.13% | 14/23 | -2.0 ± 1.0 | 1.62 | 0.26 | a neighbour fits almost as well | not measured |
| 158273850 | AstroSpectroSB1 214 d | 8.3029 | 0.14% | 0/12 | | | | on target | not measured: eclipses too shallow to time |
| 464413844 | AstroSpectroSB1 961 d | 0.7034 (halved) | 1.06% | 8/8 | -0.03 ± 0.11 | 0.01 | 1.01 | on target | **ruled out as a triple**: the dips ignore Gaia's orbit (predicted swing 11.8 min); ASAS-SN lists the star as spotted (rotating, 10.6 d) |

- **Pixel test**: 13 of 14 on the Gaia star (every other Gaia star within 60" fits worse by the frozen margin);
  TIC 307438724 not separable from a neighbour. TESS pixels cannot separate the Gaia star from its own
  unresolved partner; the timing test does that job.
- **True periods**: 2 doubled (alternate eclipses differ), 3 halved (equal dips at half the search period).
  The TTS-0071 notes that 79317673, 242946328 and 368951522 "probably" had double periods did not hold up in
  the per-eclipse check (kept at the search period).
- **Leave one season out** (data/leave_one_out.json): Tandem +0.84 to +1.19, Pendulum -0.33 to -0.55, Cinder
  -1.17 to -1.65, TIC 304862653 -0.78 to -1.08; always the same sign. TIC 229078864 jumps to -2.2 to -3.0
  (not robust).
- **Deeper against shallower eclipses** (data/survivors.json): both move the same way in all three; for Tandem
  the two sizes differ (+1.26 ± 0.04, +0.98 ± 0.04), not explained.

## Which object is the eclipsing pair? Not settled
The sign of `c` would say whether the pair is the bright star Gaia sees (+1) or its seemingly dark partner
(about -M1/M2). For astrometric-only orbits Gaia leaves that sign open; for spectroscopic orbits it should be
fixed. Our check on four published triples (data/sign_check/summary.json) was mixed: TIC 270507305 (SB1)
+0.84 ± 0.10 (passes the rule), TIC 197760286 (AstroSpectroSB1) -1.68 ± 0.19, TIC 140212820 (SB1)
-0.37 ± 0.06, TIC 324354226 not measured. Those systems need not all have the pair as the bright star, so this
does not show the convention is wrong, but it does not confirm it either. No reading in the cases depends on
the sign. (Tempting but not used: TIC 304862653's -1.02 would match "the pair is Gaia's partner" with Gaia's
masses 1.09 and 1.08 Suns almost exactly.)

## Literature (data/literature/<TIC>/literature_lookup.json, 29 Nov 2026)
No eclipse, timing or triple-star claim for any of the 14. Hits read: Bashi & Tokovinin 2024 (A&A 692, A247)
list TIC 54041318, 233938738, 244094648 and 368951522 in their table of all Gaia orbits, all below their
triple cut (ΔK > 5; TIC 54041318 has 1.9); Bailer-Jones 2026 (component masses from Gaia orbits); TESS Ten
Thousand (Kostov 2025) lists some only in its 900,000-row unvetted table; VSX entries are Gaia-classifier
imports without periods, except TIC 464413844 (ASAS-SN rotating variable, 10.648 d); APOGEE spectra exist for
TIC 399694500. "Nothing found" is not proof of novelty.

## Written predictions for Gaia DR4 (made 29 Nov 2026, before the 2 Dec release)
In each case.yaml (`predictions:` P1-P3) for Tandem, Pendulum and Cinder: DR4 orbit period ranges, the eclipses
visible in Gaia's own epoch photometry on our ephemeris, and the size `c` recomputed with DR4's orbit.
For the closest miss, TIC 304862653 (0.4003-day pair, 943-day spectroscopic orbit): DR4 refits an orbit
between 900 and 990 days, and `c` recomputed with DR4's orbit stays between -0.8 and -1.2 with the same sign;
if both hold, the 4.6x result is worth a case.

## Records
- Verdicts: runs `2026-11-29_gaia-dark-partner-triples-followup_ee1174` (one row per star and test:
  `pixel.host`, `novelty.literature`, `etv.period_check`, `etv.gaia_orbit_timing` (new test name, added to
  verdicts/tests.csv), `etv.injection_recovery`, `verdict`) and `_52db36` (Pendulum and Cinder held at lead).
- Numbers: `numbers.json`, `data/results.csv`, `data/survivors.json`; every eclipse time in `data/timing/*.npz`.
- Not done: weighing the pairs (spectra), third-light checks, eclipse-shape fits. TRICERATOPS does not apply
  (stellar triples, not planet candidates).
- Shared cache note: the project folder's lccache was over its 0.5 GB cap (0.98 GB) during this run, so the
  sign-check look-ups were cached locally (`LCCACHE_ROOT` in the scratch folder), not in the shared cache.

## Rerun
From the repo root: `python3 searches/TTS-0073/scripts/s01_gaia.py`, then `searches/TTS-0073/scripts/run_all.sh`
(about 1 hour on 4 cores, resumable), `s04_sign_check.py` (about 1 hour), `s05_figures.py`,
`s06_leave_one_out.py`, `TT_MODEL=<model> s07_summary.py --record`, `s08_survivors.py`, `s09_case_reports.py`.

## Folder number
This search was run as TTS-0072 while another thread's search (single transits around K dwarfs) took that
number on main first, so it was renumbered TTS-0073 before merging. Its verdict-table rows (runs
`2026-11-29_gaia-dark-partner-triples-followup_ee1174` and `_52db36`) keep `source: searches/TTS-0072/README.md`,
since the table is never edited; that source means this folder. Shared-cache files keep their `tts0072/` names.
