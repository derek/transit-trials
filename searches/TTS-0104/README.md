# TTS-0104: deep tests on the faint 0.75-day signal on TIC 231071856 (ruled out), plus LEO-Vetter on two earlier look-alikes

**Result: TIC 231071856's 0.7536-day signal is ruled out, and so are the two similar signals from this morning
(TIC 40893005 and TIC 299943844).** All three fail LEO-Vetter's false-alarm checks: their individual dips do not
add up the way a real, steady dip would. For TIC 231071856 the hold-out test points the same way: the dip is much
weaker in the half of the data that did not set its timing. This is the first hourly run on the DIPLO toolkit
(version 0.1.0, pinned in `requirements.lock`), which installs LEO-Vetter; before the switch LEO-Vetter was missing
from the run environment, so the two earlier signals had it "not measured".

This is a follow-up, not a new search: no new stars were searched.

## The signal

From [TTS-0103](../TTS-0103/) (subgiants slice 11, sample `subgiants-south-cvz-s11`; its
`data/triage.jsonl.gz` was read from pull request #292's branch before that merged): a 29 ppm (0.003%)
dip every 0.7536 days, 1.6 hours long, all-data score 16.8 against the frozen cutoff 14.86, passing every cheap
`periodic_gates_v7` gate. Star: T mag 9.66, Gaia DR3 4653950768661268480, 171 pc; our star measurement gives
1.52 ± 0.06 Sun radii, 0.98 ± 0.10 Sun masses (`data/deep_side_231071856.json`, `star`).

## Deep tests (frozen cutoffs `deep_tests_v8`, DIPLO 0.1.0)

| Test | Result | Source |
|---|---|---|
| LEO-Vetter (a kill test) | **failed: false-alarm flag.** At least its consistency check fails: the signal-to-noise of the separate dips does not add up like a steady dip (CHI 3.04, a real dip needs 7.8 or more); the overall strength MES 6.66 | `data/deep_side_231071856.json` |
| Hold-out (split half; information only) | not decisive, leaning against: fitted on the first half, the dip in the second half has S/N 1.5 (5.1 expected) and 0.29 of the depth; the other way round S/N 2.9 | same, `holdout` |
| Which star dims (pixel.host) | not measured: a fake dip planted on the target at this depth was not traced back to the target, so the pixel test cannot locate a dip this small | same |
| Centroid shift | information: 21.6" median offset over 43 sectors, single-sector error 11.8" (no decision at this depth) | same |
| Small/large circle photometry, neighbour circles | not measured: the dip is too weak in our own pixel photometry (4.6 times the scatter; 5 needed) | same |
| Gaia flags (RUWE 0.91, no orbit or acceleration, not a Gaia eclipsing binary, none within 2', speed scatter 0.82 km/s) | none raised | same |
| NASA full-frame (TESS-SPOC FFI) report | no report for this star (MAST, fetched 2026-11-30T16:52:12Z) | same |
| Star density and dip shape fit | not measured: stopped after 30 minutes (970 crossings; like TTS-0092 and TTS-0097, it does not fit the time box). It could not change the verdict: a failed kill test rules the signal out whatever the fit says | `scripts/deep.py` (stopped) |
| TRICERATOPS | not run: only for signals that clear the kill tests | |

Verdict rows: run `2026-11-30_subgiants-south-cvz-s11_90b28a` (final verdict `fail`), written by `scripts/record_deep.py`.

LEO-Vetter's false-alarm rule is not perfect: in our known-planet checks it wrongly flags one real planet
(LTT 1445 A b), so a LEO failure alone on a strong signal would deserve a second look. Here it agrees with the
hold-out test, and all three of today's sub-day, few-tens-of-ppm signals on subgiants failed it the same way.

## LEO-Vetter on the two earlier look-alikes

Both had passed every cheap gate, then had their deep tests end as "not measured" because LEO-Vetter was missing
and the shape fit did not finish (see their search pages). LEO-Vetter alone was run on them now, with the same
call as the deep tests (`scripts/leo_only.py`, same light-curve preparation):

| Star | Signal | LEO-Vetter | Earlier deep run | Verdict rows |
|---|---|---|---|---|
| TIC 40893005 | 0.5373 d, 34 ppm | **false alarm** (CHI 4.00, MES 8.70) | [TTS-0092](../TTS-0092/): hold-out S/N 0.7, depth ratio 0.18 | `2026-11-30_subgiants-south-cvz-s3_f96a08` |
| TIC 299943844 | 0.6527 d, 13 ppm | **false alarm** (CHI 3.29, MES 7.35) | [TTS-0097](../TTS-0097/): hold-out S/N 0.7, depth ratio 0.33; same period stronger upside down | `2026-11-30_subgiants-south-cvz-s5_c47d1a` |

Sources: `data/leo_40893005.json`, `data/leo_299943844.json`. Both are now ruled out in the verdicts table
(final verdict `fail`; the earlier `unmeasured` rows stay as history).

## Literature (TIC 231071856)

`tools/literature.py`, 2026-11-30T17:07:45Z, `data/literature_231071856/`. SIMBAD did not answer (HTTP 504), so the
look-up is incomplete. ADS full text: no hit for the TIC number; VSX: no entry. Three catalogue papers list the
star; their rows were read from the Harvard VizieR mirror:

- Avallone et al. 2022 (2022ApJ...930....7A), a TESS/Kepler spin-period study: APOGEE values 5,697 K, log g 4.22,
  1.45 Sun radii, 0.96 Sun masses, v sin i 1.7 km/s; spin period class "Suspect Detection" (no period given).
- Boettner et al. 2024 (2024A&A...692A.150B), PLATO target yields: 5,701 K, 1.48 Sun radii, 1.15 Sun masses, a "thick
  disk candidate" star. Nothing on variability.
- Valizadegan et al. 2025 (2025AJ....170..287V), ExoMiner++ vetting catalogue: one NASA detection on this star at
  113.06 days (from sectors 1-9), classed as a false positive. Unrelated to the 0.75-day signal.

None mentions a 0.75-day signal.

## Suggested test improvements

None. (LEO-Vetter "not measured" in earlier runs was a missing package in the run environment, not a test
weakness; it is fixed by the DIPLO install.)

## Files

- `scripts/side.py`: the deep steps that do not need the slow fit (hold-out, Gaia, NASA report, LEO-Vetter,
  pixels), ported from `TTS-0096/scripts/side.py` to the installed DIPLO package; `scripts/deep.py`: the toolkit's
  full `pipeline.deep_periodic` (ported from `TTS-0092`); `scripts/leo_only.py`: LEO-Vetter alone;
  `scripts/record_deep.py`: verdict rows. None changes a test or a cutoff.
- Run from a work folder holding `run/triage.jsonl` (TTS-0103's `data/triage.jsonl.gz` unzipped); for
  `leo_only.py`, pass the earlier search's unzipped `data/triage.jsonl.gz`. Light curves come from the shared cache.
- Environment: Python 3.13 venv, `uv pip install --require-hashes -r requirements.lock && diplo-setup` (plain pip
  failed here building three old source packages with the system setuptools).
