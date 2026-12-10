# NASA leftovers, trial batch (pool rows 4001-4600): one signal passes the cheap tests; the trial bar was missed

**In plain words:** one lead, and the trial of these batches did not clear its bar. NASA's automatic search of the TESS
full-frame pictures (TESS-SPOC) writes a report for every star where it sees a repeating dip, but most of those stars
never become official candidates. Ember ([TTC-0007](../../cases/TTC-0007/)) came from that pile. This batch took the next
600 stars from the pile (a fixed random order); 61 passed the star rules and 10 had a dip that looks planet-sized on
NASA's own numbers. We searched those 10 from scratch with DIPLO 0.17.2, real and upside-down. One signal (TIC 446886280,
0.611 d, 619 ppm deep) passed every cheap vetting test. It is an unvetted lead: the pixel test, LEO-Vetter and TRICERATOPS
have not run on it yet. Before reading any of the batch, we planted 40 fake planets sized to each star's noise, as the
trial rule (Q-0093, Derek, 8 Dec 2026) required: only **7 of 40** were found and passed every cheap test (95% range
9-32%), under the bar of 10, so these batches pause again (`blocked_by` in Q-0093).

## Idea and prediction (written before the run, as posted in the thread)
If at least 10 of 40 noise-sized fakes are found and pass the cheap tests, batches continue; fewer, and they pause and
Derek is told. Archive outages count as unmeasured, not as a pass. **Result: missed** (7 of 40).

## What was searched

| | |
|---|---|
| Pool | `tools/nasa_leftovers.py` (pool built 2026-12-02, see [TTS-0137](../TTS-0137/README.md)). Rows 4001-4600, claimed and screened 2026-12-09 08:41 UTC (TOI/CTOI lists re-read then, `data/nasa_batch_4001_4600.json`) |
| Screen | 10 planet-like, 51 not planet-like, 539 skipped by the star rules, 0 unreadable, 0 now a TOI/CTOI. Chooses stars only, judges nothing |
| Searched | The 10 planet-like stars, real and upside-down, 0 errors, full period range 0.5-400 d |
| Method | DIPLO 0.17.2 (newest official release; PyPI, release commit a58856f; the pin is also 0.17.1/0.17.2), `pipeline.search_star` unchanged; cheap tests `periodic_gates_v11` (newest shipped); signals from `pipeline.candidate_rows`, cutoff from `pipeline.null_cutoffs`, same code for real and upside-down. Scripts copied from TTS-0154 with the gates version raised 8 to 11 |
| Gates note | The copied scripts still said v8; a first pass of everything on v8 gave 6 of 40, the v11 re-run 7 of 40 (same fakes, same seed). Only the v11 numbers are used and recorded |
| Cutoffs | Frozen 12.0 (per-season) and 14.86 (all-data); the upside-down run did not raise them |
| Data sources | TESS-SPOC full-frame light curves and NASA DV reports from MAST, shared cache; Gaia look-ups with `GAIA_FAST=1` (one 30 s try); no cheap test uses the Gaia row, no outage affected a verdict |

## What happened (numbers from `data/numbers.json`, `data/snr_fakes_summary.json`, `data/nasa_match.json`)

1. **Fakes first (trial rule):** 40 planted with `tools/snr_fakes.py` (dips 7-30 times each star's noise, 0.5-30 d,
   on the 10 stars, seed 2760): **17 found above the cutoff (43%, 95% range 29-58%), 7 found and passed every cheap
   test (18%, 9-32%)**. Found and failed first on: flatness G1_oot 3, single-event G1_single 3, secondary eclipse G1_sec 2,
   seasons 1, odd/even 1. By planned strength: 7-12x noise: 2 of 18 passed; 12-30x: 5 of 22. Four of the 7 passes sit on
   one star (TIC 167203821), which has its own strong signal, so the 7 is spread over just 4 stars.
2. **Upside-down baseline:** 82 upside-down peaks vetted, none passed every other test, so the frozen cutoffs stand.
3. **Real signals above the cutoff:** 8 signals on 6 stars (98 real peaks vetted). 3 are on NASA's detection list
   (TCEs: TIC 110176994, 219738222, 441608578). 5 are not on the lists the toolkit reads: 4 failed a cheap test (secondary
   eclipse 1, flatness 2, odd/even at 130 d with a 1.8% dip 1) and **1 passed all: TIC 446886280, P = 0.6113 d,
   19.5 above the noise (all-data mode), depth 619 ppm.**
4. **The lead:** NASA's own report for this star (sector 39) logged a 0.6105-day signal, 5.0 Earth radii on a 1.45-solar-radius
   star, strength (MES) 10.4, 45 dips, no eclipsing-pair flag. Our peak is 0.14% longer. Never listed as a TOI or CTOI:
   NASA's automatic search logged it, but it was never listed as a candidate. A 0.6-day period with a 5-Earth-radius size
   is rare for a real planet, and this star is large (1.45 Suns), so a neighbour's eclipse is likely; the pixel test decides. **Tier: Unconfirmed signal. TRICERATOPS: unmeasured** (runbook rule 5);
   pixel test and LEO-Vetter not run in this hour; queued as Q-0125.
5. **NASA's signals versus ours:** 5 of the 10 NASA signals were matched among our peaks within 1% (at the same, half or a
   third of the period) and every one fails a cheap test or is a known TCE; 5 were not among our peaks (unmeasured, not ruled out).

## What a negative here means

With 7 of 40 noise-sized fakes passing, the search plus tests lose most real signals on these restless stars; the clean
result for the other 9 stars is weak evidence of nothing. This matches F-0012 and the 3 Dec 2026 diagnosis
(docs/nasa_leftovers_fakes).

## Hunch
Hunch: none this run (the low recovery on restless stars is already diagnosed in docs/nasa_leftovers_fakes and F-0012).

## Suggested test improvements
None new. Numbers added to F-0012 (7 of 40 noise-sized fakes kept on v11, 95% range 9-32%: clear, same cause as before).

## Files
`scripts/` (copied from TTS-0154, gates v11; `fakes_v11.py`, `record_snr_fakes.py` new), `data/` (sample, NASA batch file,
search, vetting and fake output gzipped or JSONL, `numbers.json`, `nasa_match.json`), `provenance.json`. Verdict rows:
sample `nasa-leftovers-tts0276` (real, inverted, injected) in the shared verdicts table. Whole run about 55 minutes.
