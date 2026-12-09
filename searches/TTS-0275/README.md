# TTS-0275: young stars with no NASA 2-minute light curve, searched in MIT's QLP light curves (no candidate, and a weak test)

**Result: no candidate, and the search could barely have seen one.** 94 stars in the Rho Ophiuchi and Upper Scorpius
star-forming regions (plus a few in Taurus and Sco-Cen) were searched for repeating planet-like dips in MIT's Quick-Look
Pipeline (QLP) light curves. 66 signals stood out; every one failed a cheap test (mostly the star's own spots). The
planted fakes show why that is weak news: of 160 made-up Earth-to-Neptune-sized planets, only 5 were found and none
passed the tests. Run 9 December 2026 (Pacific night of 8-9 December), hourly slot, queue file Q-0021, by Claude
(`claude-sonnet-5-5`).

## Idea and prediction (written before the run)
Young stars are noisy and spotty, so a planet search around them is hard. [TTS-0087](../TTS-0087/) searched young
groups but had to leave 191 stars unmeasured because they have no NASA TESS-SPOC light curve (mostly Rho Oph and Upper
Sco, dusty and faint). **Prediction:** QLP gives light curves for about half of them, few or no clean dips survive, and
the fakes will show that small planets are mostly invisible. **Unmeasured:** stars with no TESS data at all, and any
brightness range where fewer than 1 in 4 fakes come back.

## What was done
- **Sample:** the 191 stars of [TTS-0087's list](../TTS-0087/data/no_lightcurve.csv) with no TESS-SPOC curve (`data/sample.csv`).
  `tools/hunt_kit.py sources`: 103 have a QLP curve, **88 have no TESS sector at all** (70 Rho Oph, 18 Upper Sco): unmeasured
  (`data/sources.json`). Own TESScut curves were not needed (no star had sectors without a QLP curve).
- **Pre-filter** (`tools/prefilter.py`): 8 of the 103 were already on a published list (a NASA planet, VSX or ATLAS
  variable stars, mostly eclipsing); skipped (`data/already_listed.csv`). Lists not measured are in `data/prefilter_sources.json`.
  **95 stars searched**; 1 (TIC 148643421) had no sector with enough good data: unmeasured. 94 measured.
- **Search:** DIPLO's `pipeline.search_star` on each QLP curve, 0.5-400 d, real and upside-down (flipped) alike
  (`scripts/s1_search.py`), then every peak above SDE 8 vetted with the cheap tests of `periodic_gates_v11`
  (`scripts/s2_triage.py`), same rules for both. The cutoffs from the upside-down run (`scripts/s4_analyse.py`, `data/numbers.json`):
  12.0 and 14.86, the frozen floors; one upside-down signal passed every other test.
- **Planted fakes** (`scripts/s3_inject.py`, `data/inject_table.csv`): 160 made-up planets of 1-4 Earth radii, 0.5-50 d, in
  this sample's own QLP curves.
- **Toolkit:** DIPLO 0.17.2, release commit `a58856ff74b462c035cce13fadcdd8be1f384814` (`hunt_diplo.py show`, source
  `pypi-latest`; the pin is 0.17.1). No outside server was needed beyond the shared cache and the pre-filter's usual copies.
- No TRICERATOPS: nothing survived, so nothing to queue.

## Numbers (from `data/numbers.json` and `data/inject_table.csv`)
- 148 real peaks vetted (66 separate signals after merging copies); upside-down: 122 peaks (49 signals).
- **Signals that passed every test: 0.** First failing test of the 66: below the search cutoff 54, odd-even test 6,
  secondary-eclipse test 3, flatness test 3. The 12 above the cutoff each also fail flatness, seasons, number of transits
  or size, and several are 2-transit, 18%-deep dips that look like eclipsing stars (for example TIC 175596831, TIC 660766213).
- **Fakes by brightness** (found above the cutoff / planted, 95% range): TESS mag under 10: 4 of 65 (2-15%); 10-12: 0 of 40
  (0-9%); 12-13: 1 of 15 (1-30%); 13-14: 0 of 34 (0-10%); 14-16: 0 of 6 (0-39%). Overall 5 of 160 (1-7%), and **0 of 160 pass
  the cheap tests too** (0-2%). Every bin is under 1 in 4, so under the runbook rule **all 94 stars are unmeasured for small
  planets** here, not "clean".
- Verdict rows: 183, all `unmeasured` for `search.sde` (88 no light curve, 1 unusable, 94 searched but too weak to tell);
  run `2026-12-09_young-stars-qlp-q0021_f562ce`.

## Hunch
Hunch, not a finding: the spots on these young stars (and QLP's rougher curves) probably hide planets the size of Neptune and
smaller; this run lost 155 of 160 fakes, even more than TTS-0087's SPOC curves, which kept about half of Neptune-to-Jupiter
sizes on short orbits. Testing it would mean planting only 4-10 Earth-radius fakes, which this run did not do.

## Suggested test improvements
Weakness: the search finds almost no planted small planets on young, spotty stars (known finding
[F-0010](../../hunts/findings/F-0010.md)). Evidence: 5 of 160 fakes found, 0 passing the gates (`data/inject_table.csv`);
**likely**, not clear, since this is one sample and QLP curves, not a cause identified. Cost of loosening is not measured here (one
upside-down signal passed all other tests), so this is added as one more sighting, not a request.

Written by Claude. Prose drafted by hand: the Platform write-up tool was skipped to stay in the time box.
