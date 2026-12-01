# TTS-0115: deep tests on the faint 0.98-day signal on TIC 55525364 (ruled out)

**Result: TIC 55525364's 0.9767-day signal is ruled out.** It fails two of the deep vetting tests that can rule a
signal out on their own. LEO-Vetter flags it as a false alarm: the separate dips do not add up the way a real,
steady dip would. And the pixel test finds the dimming is better explained by light from a faint star about 50
arcseconds away than by the target. The hold-out test points the same way: in the half of the data that did not set
the dip's timing, the dip is barely there.

This is a follow-up, not a new search: no new stars were searched.

## The signal

From [TTS-0106](../TTS-0106/) (subgiants slice 13, sample `subgiants-south-cvz-s13`, `data/triage.jsonl.gz`): a
41 ppm (0.004%) dip every 0.9767 days, 5.3 hours long, all-data score 22.4, above the slice's cutoff. It
failed only the flatness gate (G1_oot) of the cheap `periodic_gates_v7` checks, and by a wide margin (34.9 against
a cut of 3, so the light between dips is far from flat). Because the flatness gate is known to be too strict on
some stars, the signal was queued for the full deep tests rather than dropped. Not a TOI, CTOI or SPOC TCE.

Star: T mag 9.63, Gaia DR3 4761811588034072064, about 221 pc, an F-type star of 6,370 K (TIC); our star
measurement gives 1.60 ± 0.05 Sun radii and 1.27 ± 0.13 Sun masses (`data/deep_side_55525364.json`, `star`).

## Deep tests (frozen cutoffs `deep_tests_v8`, DIPLO 0.1.0)

| Test | Result | Source |
|---|---|---|
| LEO-Vetter (a kill test) | **failed: false-alarm flag.** Its consistency check fails: the signal-to-noise of the separate dips does not add up like a steady dip (CHI 5.54; a real dip needs 7.8 or more). Overall strength MES 9.49 over 716 crossings | `data/leo_55525364.json`, `data/deep_side_55525364.json` |
| Which star dims (pixel.host, a kill test) | **failed:** the dimming fits best on Gaia DR3 4761812030414341632 (G 19.3, 49.8" away), not on the target; a fake dip planted on the target was traced back to the target, so the test works at this depth. To make a 41 ppm dip in the target's light, a star 9.4 magnitudes fainter would have to lose about a quarter of its light, so this most likely means the signal is not a clean dip on the target at all, rather than a real eclipsing neighbour | same, `pixels` |
| Hold-out (split half; information only) | not decisive, leaning against: fitted on the first half, the dip in the second half has S/N 0.7 (1.4 expected) and 0.52 of the depth; fitted on the second half, the first half gives S/N 1.0 (2.5 expected) and 0.42 of the depth | same, `holdout` |
| Centroid shift | information: 20.0" median offset over 42 sectors, single-sector error 6.8" | same |
| Small/large circle photometry, neighbour circles | not measured: the dip is too weak in our own pixel photometry (1.3 times the scatter; 5 needed) | same |
| Gaia flags (RUWE 0.87, no orbit or acceleration, not a Gaia eclipsing binary, none within 2', speed scatter 1.84 km/s) | none raised | same |
| NASA full-frame (TESS-SPOC FFI) report | no report for this star (MAST, fetched 2026-12-01T03:54:05Z) | same |
| Star density and dip shape fit | not run: it takes over 30 minutes on ~700 crossings and could not change the verdict, since a failed kill test rules the signal out whatever the fit says | |
| TRICERATOPS | not run: only for signals that clear the kill tests | |

Verdict rows: run `2026-12-01_subgiants-south-cvz-s13_7c6484` (final verdict `fail`), written by
`scripts/record_deep.py`.

This is the fourth sub-day, few-tens-of-ppm signal on a subgiant in the southern continuous-viewing zone to fail
LEO-Vetter's false-alarm check (after TIC 40893005, 299943844 and 231071856, [TTS-0104](../TTS-0104/)). Unlike those,
this one had already failed the flatness gate, so the deep tests here confirm the cheap gate's answer.

## Literature

`tools/literature.py`, 2026-12-01T04:04:29Z, `data/literature_55525364/`. 20 of 22 look-ups answered; SIMBAD did not
(timeout, then HTTP 504), so the look-up is incomplete. ADS full text: no hit for the TIC number; VSX: no entry. Four
catalogue papers list the star; the two about its variability were read from the Harvard VizieR mirror:

- Fetherolf et al. 2023 (2023ApJS..268....4F), variability catalogue of the TESS prime mission: in sector 6 the star
  shows a single smooth wave of 2.03 ± 0.07 days and 236 ppm amplitude. That is the star's own brightness changing
  (most likely spots on a fast-spinning star), not a dip, and not at our period.
- Avallone et al. 2022 (2022ApJ...930....7A), a TESS/Kepler spin-period study: APOGEE values 6,470 K, log g 4.25,
  1.53 Sun radii, 1.35 Sun masses, v sin i 34.6 km/s (a fast spinner: a turn every ~2.2 days or less); spin period
  class "Suspect Detection" (no period given). Our cheap-gate spin measurement found 2.20 days.
- Oelkers et al. 2018 (2018AJ....155...39O): KELT variability upper limits, listed among non-variable sources.
- Boettner et al. 2024 (2024A&A...692A.150B), PLATO target yields: a population label only, nothing on variability.

None mentions a 0.98-day signal.

## Suggested test improvements

None. (The flatness gate rejected this signal correctly here; the deep tests agree.)

## Files

- `scripts/side.py`, `scripts/leo_only.py`, `scripts/deep.py`, `scripts/record_deep.py`: copied from
  [TTS-0104](../TTS-0104/scripts/) with one change: they pick the signal row by star and period (real data, not a
  copy of a stronger signal) instead of requiring a cheap-gate PASS, because this signal failed the flatness gate.
  None changes a test or a cutoff. `deep.py` was not run.
- Run from a work folder holding `run/triage.jsonl` (TTS-0106's `data/triage.jsonl.gz` unzipped):
  `NUMBA_NUM_THREADS=1 python3 side.py 55525364 0.9767190321950856` and
  `python3 leo_only.py 55525364 0.9767190321950856 run/triage.jsonl`. Light curves come from the cache.
- Environment: Python 3.13 venv, `uv pip install --require-hashes -r requirements.lock && diplo-setup`.
