# TTS-0289: Faint hot-subdwarf candidates (Gaia G 14.5-16): no candidate, and the search is weak this faint

**Result:** No planet candidate. We drew 47 of the 12,263 Culpan et al. (2022) hot-subdwarf candidates at Gaia G 14.5-16 and
looked for a light curve. Only 19 had one (all TESS-SPOC, none QLP); 27 had no TESS light curve we could find
(**unmeasured**; no TESScut this hour). One signal (TIC 437333839, 23.09 d, 6.2% deep, SDE 11.95) passed every other cheap
test but sits just under the upside-down cutoff (12.0), so it is **not a candidate**. The negative is weak: planted giant fakes
passed only 5 of 30 times (17%, 95% range 7-34%), and 0 of 17 on stars fainter than Tmag 15.5, so those 11 of the 19 stars
are too faint to tell.

**Prediction (from the intro): met.** We expected no survivor and a weak search this faint; both held. Seven earlier hot-subdwarf runs (TTS-0044..0052) were negative too.

Idea: a planet or brown dwarf crossing a small hot star blocks a lot of light. Q-0031, DIPLO 0.17.2 (release commit
a58856f, source pypi-latest), `periodic_gates_v11`, Sonnet 5.5. Run time about 40 minutes.

## What was done
1. Culpan+2022 candidate table (VizieR `J/A+A/662/A40`), **fetched from the Harvard VizieR mirror** (vizier.cfa.harvard.edu; the
   `vizier.cds.harvard.edu` name was refused by the proxy and Strasbourg returned 404) on the date in `data/fetched_utc.txt`.
   12,263 candidates at G 14.5-16 (`data/culpan_cand_g145_16.csv`).
2. Random 90 (seed 289) matched to the TIC by position (Tmag within 1 of G): 47 stars (`data/sample.csv`).
3. Pre-filter (`tools/prefilter.py`): 0 of 47 on a published list, `data/prefilter.csv`. `hunt_kit.py sources`: 19 SPOC, 27 none.
4. Real and upside-down search plus cheap gates, scripts s1-s4 (copied from TTS-0281): `data/numbers.json`. Cutoffs from the
   upside-down run: semi 12.0, coherent 14.86; one upside-down signal passed every other gate (null survivor).
5. Planted fakes: 30 giants (8-15 Earth radii, 0.5-50 d) in these stars' own light curves: 16 found, 5 passed all gates
   (`data/inject_all.jsonl`). By Tmag: 14.5-15.0: 1 of 3 passed; 15.0-15.5: 4 of 10; 15.5-16.1: 0 of 17 (5 found).
   Small planets were not planted, so nothing is said about them.
6. Verdicts rows written (sample `hot-subdwarfs-culpan22-candidates-g145-16-q0031`). TRICERATOPS not run (rule 5): unmeasured; moot as nothing is a candidate.

Not checked: TIC 437333839's pixel test and literature (it did not reach the candidate bar).

## Shared with Q-0129 and later hunts
- The six TTS-0285 stars (TIC 220490049, 54514785, 235160288, 93734046, 455370684, 30989907) are not in this sample: no overlap.
- Q-0129 can reuse `data/culpan_cand_g145_16.csv` (all 12,263 candidates with Gaia ids, positions and G) and the VizieR Harvard recipe above.
  27 of 46 faint candidates here had no TESS sector at all, so many Culpan stars may never have a TESS curve; check `hunt_kit.py sources` first.
- The rest of this sample (the other ~12,200 stars) is not searched; only Tmag <= 15.5 stars are worth searching.

## Hunch
Hunch: none this run.

## Suggested test improvements
none. (Weak recovery at Tmag > 15.5 is faintness, not a gate problem.)
