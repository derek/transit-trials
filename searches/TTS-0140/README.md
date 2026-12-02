# TTS-0140: closer look at the 0.666-day signal on TIC 8676350 (GJ 3966, ruled out)

**Result: TIC 8676350's 0.6655-day signal is ruled out. LEO-Vetter, a published set of false-alarm checks, flags it as
a false alarm: the dip is too weak to tell apart from this star's noise (MES 5.8).** The star turns out to be GJ 3966
(V1200 Her), a known close pair of two active red dwarfs (the double star BWL 44AB) that spin fast and flare. Its
light curve carries at least seven different repeating wiggles, and this was one of the weaker ones. The other
checks point the same way: the hold-out test could not find the dip in either half of the data on its own, and Gaia
sees the extra wobble (RUWE 2.30) that an unresolved pair gives.

This is a follow-up, not a new search: no new stars were searched.

## The signal

From [TTS-0139](../TTS-0139/) (ultra-short-period search, K/M dwarfs slice 10, sample `usp-kmdwarfs-s10`;
`data/triage.jsonl.gz` there): a 445 ppm (0.045%) dip every 0.66555 days (16 hours), 0.67 hours long, S/N 7.04,
score (SDE) 16.5. It passed every cheap vetting test (`periodic_gates_v8`), but three of them only narrowly (S/N 7.04
against 7, flatness 2.92 against 3, weakest season 2.91 against 2). Not a TOI, CTOI or SPOC TCE. TTS-0139 already
warned that the star spins every 0.918 days and gives six other signals above the bar (0.342, 0.510, 0.513, 0.843,
0.854 and 1.198 days), so starspots were the most likely cause.

Star: GJ 3966 = V1200 Her = LP 275-68 = Gaia DR3 1327542647092300288, a red dwarf 17.2 pc (56 light years) away by
its Gaia DR3 parallax, T mag 10.3. Our star measurement treats it as one star: 0.359 ± 0.011 Sun radii, 0.345 ± 0.009
Sun masses (`data/side_8676350.json`, `star`). Had the dip been on this star alone, it would have been a planet of
about 0.76 Earth radii (LEO-Vetter's fit). SIMBAD also lists it as the double star BWL 44AB (WDS J16355+3501AB), so
the light TESS records is the sum of two red dwarfs and these sizes are not reliable.

## Step 1: the light curve by eye

`scripts/look.py` -> `data/fold_8676350.png`, `data/look_8676350.json` (information only; same v8 cleaning switch as
the search).

- In the cleaned light curve the dip measures 431 ± 66 ppm (S/N 6.6). It shows in both halves of the data (415 ± 94
  and 446 ± 91 ppm) but is uneven between data chunks (from 68 ± 212 to 708 ± 164 ppm).
- The same measurement at 300 random trial periods between 0.5 and 0.95 days (away from the signal and the star's
  other periods) gives a median S/N of -0.4, and 1 of 300 reaches 6.6 (95% range 0.06% to 1.9%). So something real
  repeats at this period in the cleaned light; the question is whether it is a planet or the stars' own activity.
- The period is not a simple fraction of the 0.918-day spin (ratio 0.725) or of the other six signals. With two
  spotted stars and several spin and beat periods, that does not separate a planet from activity.
- No flares remain after cleaning (no point more than 5 times the scatter above the line).

## Step 2: deep tests (frozen cutoffs `deep_tests_v8`, DIPLO 0.3.0)

`scripts/side.py` (copied from [TTS-0135](../TTS-0135/scripts/), plus the `periodic_gates_v8` cleaning switch the
search used) -> `data/side_8676350.json`.

| Test | Result |
|---|---|
| LEO-Vetter (a kill test) | **failed: false-alarm flag** (MES 5.8 over 122 dips; FA = true, FP = false). The dip is too weak compared with the light curve's own ups and downs to count as a detection |
| Hold-out (split half; information only) | not measured: each half of the data, searched on its own, gives back a 0.856-day signal (one of the star's other periods) instead of this one |
| Which star dims (pixel.host, a kill test) | failed by the rule, but **not trusted here**: the best fit puts the dip on Gaia DR3 1327542677155916672 (G 20.6, 18.4" away) by only Δχ² 3.2. That star is 9.0 magnitudes fainter than the target, beyond the 8.4 magnitudes the test itself says a host could be: it would have to dim by more than 100%, which is impossible. The target's own fit is much better than no dip (Δχ² 135). The verdict does not rest on this test |
| Centroid shift (information) | 15.1" median offset over 6 sectors, single-sector error 13.7": no clear shift |
| Small/large circle photometry, neighbour circles | not measured: the dip is too weak in our own photometry (0.4 times the scatter; 5 needed) |
| Gaia flags | **RUWE 2.30 flagged** (above 1.58: Gaia's position fit is poor, as for an unresolved pair); no orbit, acceleration or eclipse in DR3; speed scatter 4.16 km/s (cut 8.42); no Gaia eclipsing binary within 2' |
| NASA full-frame (TESS-SPOC FFI) report | no report for this star (MAST, fetched 2026-12-02T04:51:19Z) |
| Star density and dip shape fit, TRICERATOPS | not run: a failed kill test rules the signal out whatever these say, and TRICERATOPS is only for survivors |

Verdict rows: run `2026-12-02_usp-kmdwarfs-s10_9d0573` in the shared verdicts table (final verdict `fail`), written by
`scripts/record_deep.py`.

## Literature

`tools/literature.py`, 2026-12-02T04:55Z, `data/literature_8676350/` (status: found; 44 of 46 look-ups answered).
SIMBAD names include GJ 3966, V1200 Her, LP 275-68, NLTT 43154, LSPM J1635+3500, Karmn J16354+350, BWL 44AB and
WDS J16355+3501AB. 55 papers point at the star.

- It is a known **flare star and X-ray source** (ROSAT; Gershberg 1999 flare-star catalogue 1999A&AS..139..555G;
  chromospheric activity in the Palomar/MSU survey 2002AJ....123.3356G) and a known **periodic variable** (SuperWASP,
  2007A&A...467..785N; ATLAS 2018AJ....156..241H; ASAS-SN variable catalogue; TESS single-sine variables
  2023ApJS..268....4F; VSX entry V1200 Her at 0.4").
- It is a known **double star**: SIMBAD lists BWL 44AB and WDS J16355+3501AB, and multiplicity surveys include it
  (Robo-AO M-dwarf survey 2020AJ....159..139L; CARMENES close spectroscopic binaries 2025A&A...693A.228C; the 18 pc
  high-resolution imaging survey 2026arXiv261007481R). We did not read these papers in full for the pair's
  separation; the verdict does not depend on it.
- No paper found mentions a transit or a planet candidate. The ADS full-text search on "V1200 Her" and the
  all-catalogue VizieR cone were not measured (too many matches; connection cut).

## Suggested test improvements

- **Hunch (1 case):** `pixel.host` names a host that is fainter than its own brightest-possible-host limit (here G
  20.6 against a limit of 8.4 magnitudes below the target, Δχ² only 3.2). A named host that could not physically make
  the dip should probably read *not measured* rather than *fail*. Evidence: this run's `data/side_8676350.json`
  (`pixel.host` extra: `dmag_max` 8.38, best host 9.0 magnitudes fainter). Cost: none seen here, because LEO-Vetter
  rules the signal out on its own; one star is not a pattern. Logged in the ledger findings.

## Files

- `scripts/side.py`: copy of TTS-0135's, plus `gates.load('periodic_gates', 8)` so the light curve is cleaned as in
  the search. `scripts/record_deep.py`: same as TTS-0135's, only the source path changed. `scripts/look.py`: the
  by-eye fold, per-chunk depths and random-period comparison (information only). None changes a test or a cutoff.
- Run from a work folder holding `run/triage.jsonl` (TTS-0139's `data/triage.jsonl.gz` unzipped):
  `NUMBA_NUM_THREADS=1 python3 side.py 8676350 0.6655483460441584`, then `python3 look.py`.
  `TT_MODEL=claude-opus-5-5 python3 record_deep.py usp-kmdwarfs-s10 8676350 0.6655483460441584 fail "<why>" side_8676350.json`.
  Literature: `python3 tools/literature.py 8676350 --out searches/TTS-0140/data/literature_8676350`. Light curves
  come from the cache.
- Environment: Python 3.13 venv, `uv pip install --require-hashes -r requirements.lock && diplo-setup` (DIPLO 0.3.0).
- Run 2 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for Derek, as an hourly run. Whole run about 25 minutes.
