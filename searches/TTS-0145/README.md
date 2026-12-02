# NASA leftovers, batch 2: 16 stars NASA's full-frame search flagged but never listed (no candidate)

**In plain words:** no new planet candidate. NASA's automatic search of the TESS full-frame pictures (TESS-SPOC)
writes a report for every star where it finds a repeating dip, but most of those stars never become official
candidates (TOIs or CTOIs). Ember ([TTC-0007](../../cases/TTC-0007/)) came from that leftover pile. This second batch
took the next 400 stars from the pile (a fixed random order) and read NASA's report for each: 16 had a dip that looks
planet-sized on NASA's own numbers. We searched those 16 from scratch with the project's toolkit, including the
upside-down noise check. One signal got through every cheap vetting test: a shallow dip every 0.98 days on
TIC 210170166 (NASA logged the same dip, about 4 Earth radii on its numbers). It then failed LEO-Vetter, an
independent vetting tool, at both versions of its period, so it is ruled out. Everything else above the bar was
either already on NASA's 2-minute detection list or failed the cheap tests (mostly a hidden second eclipse, which
points to two stars eclipsing each other).

Run 2 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for Derek, as an hourly search (the 08 UTC NASA
leftovers slot, ops/hourly/RUNBOOK.md).

## What was searched

| | |
|---|---|
| Pool | `tools/nasa_leftovers.py`: stars with a TESS-SPOC full-frame Data Validation report minus those on the TOI or CTOI list, in a fixed random order (pool built 2026-12-02T01:52Z; see [TTS-0137](../TTS-0137/README.md)) |
| This batch | Pool rows 401-800, claimed 2026-12-02T08:49Z and screened 08:50Z (TOI/CTOI lists re-read 08:50Z: none of the 400 had become one). Screen (chooses stars only, judges nothing): a NASA signal with no eclipsing-pair flag, strength (MES) >= 10, >= 3 dips, 0.5-6 Earth radii, period > 0.5 d. 16 planet-like, 384 not, 0 unreadable (`data/nasa_batch_401_800.json`, `data/sample.csv`) |
| Searched | All 16, real and upside-down, 0 errors |
| Periods | The toolkit's full default range, 0.5-400 days |
| Method | DIPLO 0.4.0 (the pinned toolkit), `pipeline.search_star` unchanged (`scripts/srch.py`); cheap vetting tests `calibration/periodic_gates_v8.yaml` (frozen) via `pipeline.triage_star` (`scripts/triage.py`); signals per star from `pipeline.candidate_rows` and the cutoff from `pipeline.null_cutoffs`, identical for real and upside-down data (`scripts/analyse.py`). Scripts copied from TTS-0137 (names, sample label and fake-planet seed changed) |
| Survivor check | LEO-Vetter through the toolkit's `vetters.leo`, the same call as `pipeline.deep_periodic` (`scripts/leo_only.py` from TTS-0104; `scripts/leo_any.py` is the same with the passing-row filter removed so the exact-period row can be checked too) |
| Known-object lists | TOI and CTOI fetched 2026-12-02T07:32Z / 07:31Z, SPOC TCEs (file date 2026-11-26), TESS-SPOC full-frame TCE list T16 (2026-11-26T20:49Z), Planetary Systems table (2026-12-01T22:49Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

Search about 9 minutes on 4 cores (a helper took the slowest worker's last star; its duplicate output was dropped),
40 fake planets alongside, vetting tests about 7 minutes. Whole run about 35 minutes.

## What happened (numbers from `numbers.json`, `data/nasa_match.json`, `data/injections.json`, `data/leo_*.json`)

1. **Noise baseline (upside-down run, same stars):** 119 upside-down peaks were vetted; none passed every other
   test. So the frozen cutoffs stand (12.0 per-season, 14.86 all-data).
2. **Above the cutoff:** 13 signals on 9 stars (162 real peaks vetted).
   - 5 match a NASA 2-minute or full-frame detection list (TCEs): TIC 393360571 (1.855 d), TIC 88703412 (2.869 d),
     TIC 356822358 (0.858 d) and two long-period signals on TIC 381950979 (251 d and 370 d).
   - 8 are new to the lists the toolkit reads. Seven failed a cheap test: hidden secondary eclipse 4 (TIC 264171298
     at 5.52 d, TIC 386275406 at 1.612 d, TIC 10022305 at 1.444 d, TIC 404284912 at 0.602 d), odd and even dips
     differ 2 (TIC 264171298 at 80 d and 233 d, 2% deep: an eclipsing pair), light not flat between dips 1.
   - **1 passed every cheap test: TIC 210170166, 0.979 d, about 170 parts per million deep, 77 dips.** See below.
   - Not in these counts: TIC 105655329's 1.801 d signal (score 38.5, a known TCE, fails the secondary-eclipse test).
     The shared signal rule (`pipeline.candidate_rows`) merged it with a weaker 11.70 d row on the same star
     (11.70 / 1.80 = 6.5) and let that row, which is below the cutoff, stand for both. It would not change the result
     (known, and failing a test either way); the same kind of merge was seen in TTS-0134.
3. **The one signal that got through, TIC 210170166.** The search found the same dip at several nearby periods.
   The strongest versions, at the exact period 0.98053 d (about 220 ppm deep, 2.6-hour dips), all fail the
   flatness test (light between dips is not flat enough: 3.6 to 6.1 against a limit of 3). A slightly-off version
   at 0.97916 d, which smears the dips out to 3.8 hours and about 170 ppm, passes every cheap test, and the shared
   rule counts the signal as passing if any version does. Odd and even dips match and there is no second eclipse
   at either period. NASA's report lists the same dip (0.9808 d, MES 10.4, about 4 Earth radii); it was never a
   TOI or CTOI. So it went on to LEO-Vetter, an independent automatic vetting tool that the project runs on every
   survivor:
   - at 0.97916 d: **fails**, flagged as a likely astrophysical false positive (FP);
   - at 0.98053 d: **fails**, flagged as a likely false alarm (FA, a noise feature rather than a dip).

   Failing at both periods, and the flatness failure at the exact period, rule it out. TRICERATOPS (the
   false-positive probability tool) is run only on signals that no test has ruled out, so it was not run. Verdict
   rows: `vet.leo` and `verdict` for both periods (sample `nasa-leftovers-b2`).
4. **NASA's signal versus ours.** NASA's numbers only chose the stars; here is what the toolkit made of each star's
   NASA signal (the planet-like one that passed the screen). "Biggest" is the largest signal in NASA's report for
   that star.

| Pool row | Star | NASA period (d) | NASA size (Earth radii) | Biggest in NASA's report | Toolkit peak at NASA's period | Tests failed there |
|---|---|---|---|---|---|---|
| 414 | TIC 386275406 | 1.6117 | 3.9 | 3.9 | 1.6123 d, score 45.3 | secondary eclipse, flatness |
| 417 | TIC 459977686 | 7.3958 | 2.8 | 2.8 | not among the search's peaks | |
| 455 | TIC 66983185 | 1.5378 | 3.1 | 8.3 | not among the search's peaks | |
| 465 | TIC 381950979 | 52.5555 | 3.5 | 4.7 | not among the search's peaks | |
| 499 | TIC 210170166 | 0.9808 | 4.0 | 4.0 | 0.9805 d, score 34.0 | flatness (then LEO-Vetter, above) |
| 514 | TIC 289243544 | 0.6553 | 5.5 | 5.5 | 0.655 d, score 6.7 (below the floor, not vetted) | |
| 530 | TIC 356822358 | 1.7165 | 0.8 | 0.8 | 0.8582 d (half), score 477.2 | known TCE; odd/even, flatness, spin, size, duration |
| 552 | TIC 10022305 | 1.4432 | 5.6 | 5.6 | 1.4431 d, score 80.6 | secondary eclipse, flatness |
| 558 | TIC 105655329 | 1.8010 | 4.6 | 4.6 | 1.8012 d, score 38.5 | known TCE; secondary eclipse |
| 644 | TIC 88703412 | 2.8690 | 3.5 | 3.5 | 2.8685 d, score 51.0 | known TCE; secondary eclipse |
| 676 | TIC 390651389 | 0.5396 | 5.7 | 5.7 | not among the search's peaks | |
| 685 | TIC 388000857 | 13.1412 | 3.8 | 3.8 | not among the search's peaks | |
| 692 | TIC 393360571 | 1.8538 | 5.8 | 5.8 | 1.8547 d, score 57.9 | known TCE only |
| 741 | TIC 264171298 | 38.6180 | 5.7 | 5.7 | not among the search's peaks | |
| 762 | TIC 235930066 | 10.5208 | 2.4 | 2.4 | not among the search's peaks | |
| 768 | TIC 404284912 | 15.4375 | 4.3 | 4.3 | not among the search's peaks | |

   So 8 of the 16 NASA signals were picked up again (within 1%, or at half the period) and 8 were not among the
   toolkit's top peaks. TIC 393360571 at 1.855 d passes every cheap test except that it is already on NASA's
   2-minute detection list (a TCE that never became a TOI); it was not chased further here because it is not new
   to NASA's lists. TIC 66983185 passed the screen on a smaller signal beside a bigger one (8.3 Earth radii), as
   three stars did in batch 1.
5. **Fake planets (40 planted, 1-4 Earth radii, 0.5-30 d, `scripts/inject_run.py`, seed 2138):** 12 of 40 found
   above the cutoff (95% range 18-45%), 2 also passed every cheap test (1-17%); 1 more was matched below the
   cutoff. By size: 1-2 Earth radii found 3/18 (0 passed), 2-4 Earth radii found 9/22 (2 passed). One of the 12
   "found" (0.86 d on TIC 356822358) sits on that star's own 0.858 d signal, so it may not be a true recovery.
   Found fakes failed first on: secondary eclipse 6, flatness 2, odd/even 1, size 1. This is in line with batch 1
   (8/40 found, 2/40 passed): on these stars, with short full-frame light curves and a strong signal of their own,
   the search and tests keep only a few of the planted planets.

## What a negative here means (and doesn't)

The search and tests together keep only about one in twenty planted small planets on these stars (2 of 40), so a
clean negative on this batch is weak evidence that nothing is there. NASA's automatic search logged all 16
signals, but none was ever listed as a candidate, and the toolkit's tests agree with that for every signal it
found again, TIC 210170166 included once LEO-Vetter is counted.

## Suggested test improvements

- (hunch, adds numbers to an existing finding) The candidate rule takes a signal as passing if any of its nearby
  period versions passes. On TIC 210170166 the exact-period versions (4 rows) all failed the flatness test, and a
  version 0.14% off in period, with the dip smeared to 3.8 hours, passed everything; LEO-Vetter then failed both.
  One star, so a hunch; the cost of the other choice (judging only the strongest version) was not measured here.
  Added to the ledger's Findings.
- The batch 1 notes (strong own signal hides planted planets; screen picks stars for a small leftover signal) got
  more numbers here: found 12/40, passed 2/40; 1 of 16 picked stars (TIC 66983185) chosen for a small signal beside
  an 8.3-Earth-radius one. Added to those lines in the ledger rather than new items.

## Files

- `scripts/srch.py`, `triage.py`, `analyse.py`, `inject_run.py`, `record_inject.py`: copied from TTS-0137 (names,
  sample label, fake-planet seed changed). `scripts/nasa_match.py`: compares each star's NASA signal with the
  toolkit's peaks (new here; TTS-0137 did this inline). `scripts/leo_only.py`: from TTS-0104. `scripts/leo_any.py`:
  the same, for any row at a period. `scripts/record_deep.py`: from TTS-0140, source path changed.
- `data/`: sample, NASA batch file, known-list fetch times, search and vetting output (gzipped), fakes,
  LEO-Vetter output for both periods. `numbers.json`: the headline numbers. `provenance.json`: versions and hashes.
- Verdict rows: sample `nasa-leftovers-b2` in the shared verdicts table (real, upside-down, injected, and the
  LEO-Vetter/verdict rows for TIC 210170166).

To rerun: install the pin (`requirements.lock`), then in a work folder with `sample.csv`:
`python3 srch.py K 4` for K = 0..3, `python3 inject_run.py K 4 10 2138` for K = 0..3, `python3 triage.py run`,
`TT_MODEL=<model> python3 analyse.py run out`, `NUMBERS=out/numbers.json python3 record_inject.py run out/injections.json`,
`python3 nasa_match.py nasa_batch_401_800.json run out/nasa_match.json`,
`python3 leo_only.py 210170166 0.979156473870758 run/triage.jsonl` and
`python3 leo_any.py 210170166 0.980534781810819 run/triage.jsonl`.
