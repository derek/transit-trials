# NASA leftovers, batch 3: 20 stars NASA's full-frame search flagged but never listed (no candidate)

**In plain words:** no new planet candidate. NASA's automatic search of the TESS full-frame pictures (TESS-SPOC)
writes a report for every star where it finds a repeating dip, but most of those stars never become official
candidates (TOIs or CTOIs). Ember ([TTC-0007](../../cases/TTC-0007/)) came from that leftover pile. This third batch
took the next 400 stars from the pile (a fixed random order) and read NASA's report for each: 20 had a dip that looks
planet-sized on NASA's own numbers. We searched those 20 from scratch with the project's toolkit, including the
upside-down noise check. No signal passed every cheap vetting test. Of the signals above the bar, six were already on
NASA's detection lists, and the eleven new ones each failed at least one cheap test, most often because the light
between dips was not flat or because of a hidden second eclipse (a sign of two stars eclipsing each other). One of
them, a 5.58-day dip on TIC 178534327, failed only the flatness test; it is noted as a lead in the ledger, not a candidate.

Run 2 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for Derek, as an hourly search (the 14 UTC NASA
leftovers slot, ops/hourly/RUNBOOK.md).

## What was searched

| | |
|---|---|
| Pool | `tools/nasa_leftovers.py`: stars with a TESS-SPOC full-frame Data Validation report minus those on the TOI or CTOI list, in a fixed random order (pool built 2026-12-02T01:52Z; see [TTS-0137](../TTS-0137/README.md)) |
| This batch | Pool rows 801-1200, claimed 2026-12-02T14:50Z and screened 14:51Z (TOI/CTOI lists re-read 14:50Z: none of the 400 had become one). Screen (chooses stars only, judges nothing): a NASA signal with no eclipsing-pair flag, strength (MES) >= 10, >= 3 dips, 0.5-6 Earth radii, period > 0.5 d. 20 planet-like, 380 not, 0 unreadable (`data/nasa_batch_801_1200.json`, `data/sample.csv`) |
| Searched | All 20, real and upside-down, 0 errors |
| Periods | The toolkit's full default range, 0.5-400 days |
| Method | DIPLO 0.4.0 (the pinned toolkit), `pipeline.search_star` unchanged (`scripts/srch.py`); cheap vetting tests `calibration/periodic_gates_v8.yaml` (frozen) via `pipeline.triage_star` (`scripts/triage.py`); signals per star from `pipeline.candidate_rows` and the cutoff from `pipeline.null_cutoffs`, identical for real and upside-down data (`scripts/analyse.py`). Scripts copied from TTS-0145 (sample label, seed and paths changed; one speed switch, below) |
| Known-object lists | TOI and CTOI 2026-12-02T07:32Z / 07:31Z, SPOC TCEs (file date 2026-11-26), TESS-SPOC full-frame TCE list T16 (2026-11-26T20:49Z), Planetary Systems table (2026-12-01T22:49Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

Search about 5 minutes on 4 cores, 40 fake planets alongside; vetting tests about 17 minutes (slowed by the Gaia
outage below). Whole run about 45 minutes.

**Gaia outage.** On Gaia DR4 release day the Gaia mirror the toolkit uses (ARI Heidelberg) reset every connection
from about 15:00 UTC, and ESA's own Gaia archive returned a web page instead of data. The first vetting attempt hung
on these look-ups (up to 300 s per try), so it was stopped and re-run from scratch with `GAIA_FAST=1`
(`scripts/triage.py`), which gives each Gaia look-up a single 30-second try. The star's Gaia row is then left empty
("not measured"). No cheap test in `periodic_gates_v8` uses the Gaia row (every signal's test list in
`data/triage.jsonl.gz` has no Gaia-based test and no "not measured" test), so no verdict depends on it. Real and
upside-down runs were treated the same way.

## What happened (numbers from `numbers.json`, `data/nasa_match.json`, `data/injections.json`)

1. **Noise baseline (upside-down run, same stars):** 113 upside-down peaks were vetted; none passed every other
   test. So the frozen cutoffs stand (12.0 per-season, 14.86 all-data).
2. **Above the cutoff:** 17 signals on 13 stars (192 real peaks vetted).
   - 6 match a NASA detection list (TCEs): TIC 259006174 (1.940 d and 9.68 d), TIC 361837196 (1.938 d),
     TIC 329273647 (62.6 d), TIC 255736798 (two rows near 0.829 d).
   - 11 are new to the lists the toolkit reads (9 stars), and every one failed a cheap test. First failure:
     light not flat between dips 6 (TIC 364903358 8.58 d, TIC 178534327 5.58 d, TIC 262039186 3.23 d,
     TIC 271436672 3.17 d and 0.79 d, TIC 288962151 1.62 d); hidden secondary eclipse 3 (TIC 365931484 2.38 d,
     TIC 398985961 0.956 d with a 10% deep dip, TIC 271436672 0.576 d); odd and even dips differ 1 (TIC 255844666
     1.26 d); dips not seen in each season 1 (TIC 242103267 4.90 d).
   - **0 passed every cheap test**, so nothing went on to LEO-Vetter or TRICERATOPS.
3. **TIC 178534327, 5.585 d, about 2,400 ppm deep (11 dips).** It passes every cheap test except flatness, which it
   fails clearly (8.0 against a limit of 3). The analysis script, carried over from earlier runs, still records a
   signal that fails *only* flatness as "held for re-check" rather than ruled out (a rule from before flatness v7);
   so its verdict row says `unmeasured`, not `fail`. NASA's report has the same dip (5.5885 d, about 4 Earth radii)
   beside a larger signal (5.0 Earth radii). It is listed in the ledger as a low-priority lead for a closer look;
   it is not a candidate.
4. **NASA's signal versus ours.** NASA's numbers only chose the stars. 15 of the 20 NASA signals were found again
   among the toolkit's peaks (3 at half or double the period); 5 were not among the peaks
   (TIC 364903358, 23793887, 58731793, 329273647, 264345001): unmeasured, not ruled out. Per-star table:
   `data/nasa_match.json`.
5. **Fake planets (40 planted, 1-4 Earth radii, 0.5-30 d, `scripts/inject_run.py`, seed 2139):** 12 of 40 found
   above the cutoff (95% range 18-45%), 5 also passed every cheap test (5-26%); 5 more were matched below the
   cutoff. By size and period: 1-2 Earth radii found 5/18 (2 passed); 2-4 Earth radii, 0.5-3 d found 7/10 (3 passed);
   2-4 Earth radii, 3-30 d found 0/12 (under 24%). Matched fakes failed first on: secondary eclipse 3, size 2,
   seasons 1, flatness 1. Batches 1 and 2 kept 2/40 each.

## What a negative here means (and doesn't)

The search and tests together keep about one in eight planted small planets on these stars (5 of 40), and none of
the twelve 2-4 Earth-radius planets planted at 3-30 days was found, so a clean negative on this batch is weak
evidence that nothing is there. NASA's automatic search logged all 20 signals, but none was ever listed as a
candidate, and the toolkit's tests agree with that for every signal it found again.

## Suggested test improvements

- (hunch, adds numbers to an existing finding) Planted 2-4 Earth-radius planets at 3-30 days: 0 of 12 found
  (95% range 0-24%), against 7 of 10 at 0.5-3 days. Same pattern as the batch 1 note (strong own signal and short
  full-frame light curves hide planted planets); added to that ledger line, not a new item. Cost of any change not
  measured.
- Not a test change, a script note: `scripts/analyse.py` (copied forward since TTS-0126) still holds "fails only
  flatness" signals as unmeasured. Later NASA-leftovers runs should decide whether to drop that hold; it changes
  only how a failure is labelled, not any cutoff.

## Files

- `scripts/srch.py`, `triage.py`, `analyse.py`, `inject_run.py`, `record_inject.py`, `nasa_match.py`: copied from
  TTS-0145 (sample label, seed, paths changed; `triage.py` gains the `GAIA_FAST` switch).
- `data/`: sample, NASA batch file, known-list fetch times, search and vetting output (gzipped), fakes.
  `numbers.json`: the headline numbers. `provenance.json`: versions and hashes.
- Verdict rows: sample `nasa-leftovers-b3` in the shared verdicts table (real, upside-down, injected).
