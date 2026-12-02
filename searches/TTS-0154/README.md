# NASA leftovers, batch 4: 11 stars NASA's full-frame search flagged but never listed (no candidate)

**In plain words:** no new planet candidate. NASA's automatic search of the TESS full-frame pictures (TESS-SPOC)
writes a report for every star where it finds a repeating dip, but most of those stars never become official
candidates (TOIs or CTOIs). Ember ([TTC-0007](../../cases/TTC-0007/)) came from that leftover pile. This fourth batch
took the next 400 stars from the pile (a fixed random order) and read NASA's report for each: 11 had a dip that looks
planet-sized on NASA's own numbers. We searched those 11 from scratch with the project's toolkit, including the
upside-down noise check. No signal passed every cheap vetting test. Of the 8 signals above the bar, one was already
on NASA's detection lists, and the seven new ones each failed a cheap test: three showed a hidden second eclipse and
four had odd and even dips of different depths, both signs of two stars eclipsing each other rather than a planet.

Run 2 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for Derek, as an hourly search (the 20 UTC NASA
leftovers slot, ops/hourly/RUNBOOK.md).

## What was searched

| | |
|---|---|
| Pool | `tools/nasa_leftovers.py`: stars with a TESS-SPOC full-frame Data Validation report minus those on the TOI or CTOI list, in a fixed random order (pool built 2026-12-02T01:52Z; see [TTS-0137](../TTS-0137/README.md)) |
| This batch | Pool rows 1201-1600, claimed 2026-12-02T20:48Z and screened 20:49Z (TOI/CTOI lists re-read 20:49Z: none of the 400 had become one). Screen (chooses stars only, judges nothing): a NASA signal with no eclipsing-pair flag, strength (MES) >= 10, >= 3 dips, 0.5-6 Earth radii, period > 0.5 d. 11 planet-like, 389 not, 0 unreadable (`data/nasa_batch_1201_1600.json`, `data/sample.csv`) |
| Searched | All 11, real and upside-down, 0 errors |
| Periods | The toolkit's full default range, 0.5-400 days |
| Method | DIPLO 0.4.0 (the pinned toolkit), `pipeline.search_star` unchanged (`scripts/srch.py`); cheap vetting tests `calibration/periodic_gates_v8.yaml` (frozen) via `pipeline.triage_star` (`scripts/triage.py`); signals per star from `pipeline.candidate_rows` and the cutoff from `pipeline.null_cutoffs`, identical for real and upside-down data (`scripts/analyse.py`). Scripts copied from TTS-0149 (sample label, seed and paths changed) |
| Known-object lists | TOI and CTOI 2026-12-02T20:50Z, SPOC TCEs (file date 2026-12-02T20:50Z), TESS-SPOC full-frame TCE list T16 (2026-12-02T20:50Z), Planetary Systems table (2026-12-02T20:50Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

Search about 4 minutes on 4 cores, 40 fake planets alongside; vetting tests about 11 minutes. Whole run about
35 minutes. Gaia look-ups ran with `GAIA_FAST=1` (one 30-second try each, as in TTS-0149) as a guard against the
DR4-day Gaia outages; no cheap test in `periodic_gates_v8` uses the Gaia row, so no verdict depends on it. The
light-curve cache was kept on the container's own disk (`LCCACHE_ROOT`), a speed choice only.

## What happened (numbers from `numbers.json`, `data/nasa_match.json`, `data/injections.json`)

1. **Noise baseline (upside-down run, same stars):** 88 upside-down peaks were vetted; none passed every other
   test. So the frozen cutoffs stand (12.0 per-season, 14.86 all-data).
2. **Above the cutoff:** 8 signals on 8 stars (107 real peaks vetted).
   - 1 matches a NASA detection list (TCE): TIC 289355335 (5.278 d).
   - 7 are new to the lists the toolkit reads, and every one failed a cheap test. First failure:
     hidden secondary eclipse 3 (TIC 81315569 1.305 d, TIC 387068572 1.193 d, TIC 243323729 0.576 d);
     odd and even dips differ 4 (TIC 90953428 72.6 d, TIC 412113221 27.2 d with a 1.4% deep dip,
     TIC 236987170 21.4 d, TIC 140301052 0.747 d). The three long-period ones are deep (0.5-1.4%), the usual look of
     an eclipsing pair caught at the wrong multiple of its period.
   - **0 passed every cheap test**, so nothing went on to LEO-Vetter or TRICERATOPS.
3. **NASA's signal versus ours.** NASA's numbers only chose the stars. 7 of the 11 NASA signals were found again
   among the toolkit's peaks (1 at double the period); every one of those failed at least one cheap test or is a
   known TCE (TIC 468669154's 1.3996 d signal is marked as a copy of a stronger row at the same period and fails
   odd/even). 4 were not among the peaks (TIC 236987170 7.52 d, TIC 300244770 52.4 d, TIC 14569534 8.06 d,
   TIC 412113221 8.90 d): unmeasured, not ruled out. Per-star table: `data/nasa_match.json`.
4. **Fake planets (40 planted, 1-4 Earth radii, 0.5-30 d, `scripts/inject_run.py`, seed 2140):** 9 of 40 found
   above the cutoff (95% range 12-38%), 2 also passed every cheap test (1-17%); 1 more was matched below the cutoff.
   By size and period: 1-2 Earth radii found 0/20 (under 3/20, so under 15%); 2-4 Earth radii, 0.5-3 d found 4/6
   (1 passed); 2-4 Earth radii, 3-30 d found 5/14 (1 passed). Found fakes failed first on: flatness 3, secondary
   eclipse 3, odd/even 1. Batches 1-3 kept 2/40, 2/40 and 5/40.

## What a negative here means (and doesn't)

The search and tests together keep about one in twenty planted small planets on these stars (2 of 40), and no
planted planet smaller than twice Earth's size was found at all, so a clean negative on this batch is weak
evidence that nothing is there. NASA's automatic search logged all 11 signals, but none was ever listed as a
candidate, and the toolkit's tests agree with that for every signal it found again.

## Suggested test improvements

- None new. (hunch, numbers added to the existing TTS-0137 ledger line on hidden fakes) Planted planets on these
  busy, short full-frame light curves: 0 of 20 at 1-2 Earth radii found, and 3 of the 9 found fakes failed the
  hidden-second-eclipse test on stars that carry their own eclipse-like signal (TIC 300244770 twice,
  TIC 236987170). Cost of any change not measured.

## Files

- `scripts/srch.py`, `triage.py`, `analyse.py`, `inject_run.py`, `record_inject.py`, `nasa_match.py`: copied from
  TTS-0149 (sample label, seed, paths changed).
- `data/`: sample, NASA batch file, known-list fetch times, search and vetting output (gzipped), fakes.
  `numbers.json`: the headline numbers. `provenance.json`: versions and hashes.
- Verdict rows: sample `nasa-leftovers-b4` in the shared verdicts table (real, upside-down, injected).
