# TTS-0135: closer look at the 0.688-day signal on TIC 116759515 (LHS 1495, ruled out)

**Result: TIC 116759515's 0.6884-day signal is ruled out. The dip is real and steady, but it does not come from the
target star.** The pixel test finds that the dimming is centred on a much fainter star 40.8 arcseconds away (Gaia
DR3 439801490016216832, G 17.5), about two TESS pixels from the target. To make a 0.045% dip in the combined light,
that faint star would have to dim by roughly 9% every 16.5 hours, which is what a small eclipsing binary (two stars
passing in front of each other) in the background does. LEO-Vetter, run as a separate check, also raises its
false-alarm flag.

This is a follow-up, not a new search: no new stars were searched.

## The signal

From [TTS-0134](../TTS-0134/) (ultra-short-period search, K/M dwarfs slice 9, sample `usp-kmdwarfs-s9`;
`data/triage.jsonl.gz` there): a 442 ppm (0.044%) dip every 0.68838 days, 1.16 hours long, S/N 15.6, score (SDE)
19.6 per season and 20.3 for all data together, seen in all three TESS seasons (season S/N 7.0, 9.5, 9.9). It passed
every cheap vetting test (`periodic_gates_v7`) except the flatness test (G1_oot), which it failed narrowly (3.14 and
3.56 against a limit of 3). Not a TOI, CTOI or SPOC TCE at this period.

Star: LHS 1495 = Ross 341 = G 174-31 = Gaia DR3 439801494314097664, a red dwarf (3,405 K in the TIC) 26.0 pc
(85 light years) away, T mag 10.6, a fast-moving nearby star. Our star measurement: 0.422 ± 0.013 Sun radii, 0.416
± 0.010 Sun masses (`data/side_116759515.json`, `star`). Had the dip been on this star, it would have been a planet
of about 1 Earth radius.

## Step 1: the light curve by eye

`scripts/look.py` -> `data/fold_116759515.png`, `data/look_116759515.json` (information only).

- The folded dip is clean and V-to-U shaped, 1.2 hours long. There are no flares big enough to matter (no point
  more than 5 times the scatter above the line).
- The flatness failure is **not** the star's spots or flares. With the same binning, the flatness score at 291
  random trial periods between 0.5 and 0.95 days (no dip there) has a median of 1.17 (68% of trials 0.67-1.62),
  and only 1 of 291 reaches 3 (95% range 0.06% to 1.9%). Folded at the signal's period, it is well above that
  (4.4 in this copy, whose bins sit differently from the toolkit's; the toolkit's own value is 3.1). The extra
  structure is a slight brightening of 60-100 ppm about a quarter of an orbit before each dip. So the leftover
  wiggle belongs to the signal, not to the star's general activity; the ledger line asked for the deep tests in
  exactly that case.

## Step 2: deep tests (frozen cutoffs `deep_tests_v8`, DIPLO 0.2.0)

`scripts/side.py` (copied unchanged from [TTS-0123](../TTS-0123/scripts/)) -> `data/side_116759515.json`.

| Test | Result |
|---|---|
| Which star dims (pixel.host, a kill test) | **failed.** The dip fits best on Gaia DR3 439801490016216832 (G 17.5, 40.8" away): its fit is better than the target's by Δχ² 212 (9 is needed). 4 sectors used, none dropped; the planted-dip control traced back to the target, so the test is trusted here |
| LEO-Vetter (a kill test) | **failed: false-alarm flag** (MES 14.8 over 114 dips, CHI 20.1; FA = true, FP = false) |
| Hold-out (split half; information only) | passes: the dip shows up again in the half of the data that did not set its timing, both ways (weaker direction S/N 4.7 over 57 predicted dips, depth 0.69 of the fitted half). The signal is real; the question is only which star makes it |
| Centroid shift (information) | 22.1" median offset over 4 sectors, single-sector error 5.1": the light's centre moves during the dip, as expected if a neighbour dims |
| Small/large circle photometry (information) | not measured: cannot tell on-target from 1 pixel away within 4 sigma |
| Neighbour circles (information) | 8 neighbours bright enough to cause the dip were measured; 2 not excluded, the 40.8" star among them |
| Gaia flags (RUWE 1.34, no orbit, acceleration or eclipse, speed scatter 1.13 km/s, no Gaia eclipsing binary within 2') | none raised |
| NASA full-frame (TESS-SPOC FFI) report | no report for this star (MAST, fetched 2026-12-02T01:50:11Z) |
| Star density and dip shape fit, TRICERATOPS | not run: a failed kill test rules the signal out whatever these say, and TRICERATOPS is only for survivors |

Verdict rows: run `2026-12-02_usp-kmdwarfs-s9_5234d9` in the shared verdicts table (final verdict `fail`), written by
`scripts/record_deep.py`. TTS-0134's `unmeasured` ("held for re-check") flatness row stays as it was.

## Literature

`tools/literature.py`, 2026-12-02, `data/literature_116759515/` (status: found). SIMBAD names: LHS 1495, Ross 341,
G 174-31, LTT 11004, NLTT 9837, LFT 254, LSPM J0306+5103, Koenig 2, Ci 20 206.

- SIMBAD's papers on the star are proper-motion, distance and nearby-star catalogues (Ross 1926, Luyten, LSPM-North,
  Gaia Catalogue of Nearby Stars 2021), M-dwarf chemistry surveys (2020AJ....159...30H, 2022ApJ...927..122H) and
  target lists for future telescopes (Bioverse 2023AJ....165..267H, HPIC 2024AJ....167..139T, HWO 2025PASP..137j4402T).
  None mentions a dip or a companion.
- ADS full-text hits on "Koenig 2", "Ross 341", "Ci 20 206" and "G 174-31" are unrelated papers (the names are
  common strings), except 1987AJ.....94.1077H (photographic astrometry of proper-motion stars).
- No VSX entry and no catalogue row in the variable-star, eclipsing-binary or TESS candidate tables within 5". The
  all-catalogue VizieR cone was not measured (the Harvard copy cut the connection).

The neighbour that carries the dip (Gaia DR3 439801490016216832) was not looked up separately; the pixel result does
not depend on it being a known variable.

## Suggested test improvements

None. The cheap flatness test held this signal back and the deep tests ruled it out; the system worked as designed,
and one star is not a pattern.

## Files

- `scripts/side.py`: unchanged copy from TTS-0123. `scripts/record_deep.py`: same, only the source path changed.
  `scripts/look.py`: the by-eye fold and flatness comparison (information only). None changes a test or a cutoff.
- Run from a work folder holding `run/triage.jsonl` (TTS-0134's `data/triage.jsonl.gz` unzipped):
  `NUMBA_NUM_THREADS=1 python3 side.py 116759515 0.6883812059553256`, then `python3 look.py`.
  `TT_MODEL=claude-opus-5-5 python3 record_deep.py usp-kmdwarfs-s9 116759515 0.6883812059553256 fail "<why>" side_116759515.json`.
  Light curves come from the cache.
- Environment: Python 3.13 venv, `uv pip install --require-hashes -r requirements.lock && diplo-setup`.
- Run 2 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for Derek, as an hourly run. Whole run about 25 minutes.
