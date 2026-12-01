# TTS-0123: deep tests on the 0.617-day signal on TIC 445501347 (GJ 82, ruled out)

**Result: TIC 445501347's 0.6167-day signal is ruled out.** Two independent deep tests say it is not a steady,
repeating dip. LEO-Vetter flags it as a false alarm: the separate dips do not add up the way a real dip would. And
the hold-out test finds no dip at all in the half of the data that did not set its timing, in either direction,
where a real dip of this size should have shown up clearly. The star, GJ 82 (V596 Cas), is a known flare star that
spins once every 1.38 days, so its light is busy; this signal was most likely a chance alignment of that activity.

This is a follow-up, not a new search: no new stars were searched.

## The signal

From [TTS-0122](../TTS-0122/), which re-vetted slice 1 of the ultra-short-period search ([TTS-0021](../TTS-0021/),
sample `usp-kmdwarfs-nearest500`) under `periodic_gates_v7` (`data/slice1_v7/triage.jsonl.gz` there): a 341 ppm
(0.034%) dip every 0.6167 days, 1.5 hours long, S/N 9.0, score (SDE) 21.8 per season, which passed every cheap
gate. Not a TOI, CTOI or SPOC TCE at this period.

Star: GJ 82 = V596 Cas = Gaia DR3 505516521175942784, a red dwarf (M4Ve, 3,230 K in the TIC) 13.1 pc away, T mag 9.5.
Our star measurement: 0.390 ± 0.012 Sun radii, 0.381 ± 0.009 Sun masses (`data/side_445501347.json`, `star`). A
real dip of this depth would be a planet of roughly 0.8 Earth radii.

## Deep tests (frozen cutoffs `deep_tests_v8`, DIPLO 0.2.0)

| Test | Result | Source |
|---|---|---|
| LEO-Vetter (a kill test) | **failed: false-alarm flag.** Overall strength MES 5.49 over 73 crossings; its consistency check CHI is 4.23 where a real dip needs 7.8 or more | `data/leo_445501347.json`, `data/side_445501347.json` |
| Hold-out (split half; information only) | **dip missing both ways.** Fitted on the first half, the second half shows S/N -0.07 where 5.2 was expected (37 predicted dips); fitted on the second half, the first half shows S/N -0.5 where 3.1 was expected (36 dips). The measured depth is zero or slightly negative in both | same, `holdout` |
| Which star dims (pixel.host) | not measured: the check plants a fake dip on the target first, and it was not traced back to the target (2 sectors used, 1 dropped for poor image alignment), so the test could not be trusted here | same, `pixels` |
| Small/large circle photometry, neighbour circles | not measured: the dip is too weak in our own pixel photometry (1.1 times the scatter; 5 needed) | same |
| Centroid shift | information: 10.3" median offset over 2 sectors, single-sector error 2.8" | same |
| Gaia flags (RUWE 1.31, no orbit, acceleration or eclipse, motion change S/N 0.62, speed scatter 1.24 km/s) | none raised except "variable" (Gaia class SOLAR_LIKE, i.e. spots and flares) | same |
| NASA full-frame (TESS-SPOC FFI) report | no report for this star (MAST, fetched 2026-12-01T12:51:21Z) | same |
| Star density and dip shape fit, TRICERATOPS | not run: a failed kill test rules the signal out whatever these say, and TRICERATOPS is only for survivors | |

Verdict rows: run `2026-12-01_usp-kmdwarfs-nearest500_3399a2` (final verdict `fail`), written by
`scripts/record_deep.py`.

The upside-down copy of this star's light curve also produced strong signals in TTS-0122 (best SDE 15.3 at 4.14 d,
failing the flatness, spot-echo and single-event checks), another sign that its light carries a lot of structure
that can line up by chance.

## Literature

`tools/literature.py`, 2026-12-01T12:54:26Z, `data/literature_445501347/` (status: found). Catalogue rows were read
from the Harvard VizieR mirror on 2026-12-01; the arXiv paper from its source files.

- VSX (B/vsx): V0596 Cas, type UV (a flare star), M4Ve. ASAS-SN variable catalogue (II/366) agrees (UV, no period).
- Oelkers et al. 2018 (2018AJ....155...39O, J/AJ/155/39 table 6): spin period 1.3814 d from KELT. The TESS periodic
  variable catalogue (2025ApJS..276...57G, J/ApJS/276/57) gives 1.381074 d, type ROT. Our signal is not that period
  or a simple multiple of it (1.381 / 0.6167 = 2.24).
- Valizadegan et al. 2025 (2025AJ....170..287V, J/AJ/170/287 table 13): NASA's 2-minute pipeline did flag this star
  once, in sector 58, at **6.98 d** (MES 11.9), and that paper's machine-learning model labels it a false positive.
  This matches the 6.90 d, ~1,600 ppm signal our search also saw on the star, which fails our single-event check
  (one dip, most likely a flare edge, carries it). It is not the 0.617 d signal.
- Destriez et al. 2026 (arXiv:2610.31006), substellar companions of M dwarfs within 15 pc from Gaia astrometry,
  radial velocities and imaging: lists GJ 82 as a "GP cand." (possible giant planet on a wide orbit, from Gaia's
  proper-motion anomaly). That is a different kind of signal (a slow wobble over years), not related to a 15-hour
  dip; our own Gaia motion-change check on DR3 alone gives S/N 0.62. Worth noting for the Gaia DR4 wobble searches.
- Also listed in the POKEMON speckle survey of nearby M dwarfs (2024AJ....167...56C, 2024AJ....167..174C,
  2026AJ....172...40C) and the HWO target list (2025PASP..137j4402T): survey samples, nothing on a short-period dip.
- ADS full-text hits for "G 220-4" and "GJ 82" are unrelated papers (the names are common strings); "Ross 15" not
  measured (too common a phrase).

None mentions a 0.617-day signal.

## Suggested test improvements

None. The cheap gates let this signal through, but that is what they are for: the deep tests caught it, and one
signal is not a pattern.

## Files

- `scripts/side.py`, `scripts/leo_only.py`, `scripts/record_deep.py`: copied from [TTS-0115](../TTS-0115/scripts/)
  (record_deep.py's source path changed). None changes a test or a cutoff.
- Run from a work folder holding `run/triage.jsonl` (TTS-0122's `data/slice1_v7/triage.jsonl.gz` unzipped):
  `NUMBA_NUM_THREADS=1 python3 side.py 445501347 0.6166504963959094` and
  `python3 leo_only.py 445501347 0.6166504963959094 run/triage.jsonl`. Light curves come from the cache.
- Environment: Python 3.13 venv, `uv pip install --require-hashes -r requirements.lock && diplo-setup`.
- Whole run about 25 minutes, most of it writing up.
