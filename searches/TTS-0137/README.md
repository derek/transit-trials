# NASA leftovers, batch 1: 19 stars NASA's full-frame search flagged but never listed (no candidate)

**In plain words:** no new planet candidate. NASA's automatic search of the TESS full-frame pictures (TESS-SPOC)
writes a report for every star where it finds a repeating dip, but most of those stars never become official
candidates (TOIs or CTOIs). About 108,700 stars are in that leftover pile; Ember ([TTC-0007](../../cases/TTC-0007/))
came from it. This first batch took the next 400 stars from the pile (a fixed random order) and read NASA's report
for each: 19 had a dip that looks planet-sized on NASA's own numbers. We searched those 19 from scratch with the
project's toolkit, including the upside-down noise check. Thirteen signals cleared the bar; three of them are on
NASA's list of 2-minute detections (SPOC TCEs), and the other ten all failed the cheap vetting tests, most of them
several at once (a hidden second eclipse, light that is not flat between dips, the star's spin period). The
upside-down run let nothing through, so the normal frozen bar was used.

Run 2 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for Derek, as an hourly search (the 02 UTC NASA
leftovers slot, ops/hourly/RUNBOOK.md).

## What was searched

| | |
|---|---|
| Pool | `tools/nasa_leftovers.py`: every star with a TESS-SPOC full-frame Data Validation report (114,536), minus those on the TOI or CTOI list (5,859), = 108,677 stars in a fixed random order (seed 20261202; pool built 2026-12-02T01:52Z, lists fetched then) |
| This batch | Pool rows 1-400, claimed 2026-12-02T02:48Z and screened 02:49Z (TOI/CTOI lists re-read 02:48Z: none of the 400 had become one). Screen (chooses stars only, judges nothing): a NASA signal with no eclipsing-pair flag, strength (MES) >= 10, >= 3 dips, 0.5-6 Earth radii, period > 0.5 d. 19 planet-like, 381 not, 0 unreadable (`data/nasa_batch_1_400.json`, `data/sample.csv`) |
| Searched | All 19, real and upside-down, 0 errors |
| Periods | The toolkit's full default range, 0.5-400 days |
| Method | DIPLO 0.3.0 (the pinned toolkit), `pipeline.search_star` unchanged (`scripts/srch.py`); cheap vetting tests `calibration/periodic_gates_v8.yaml` (frozen, current for DIPLO 0.3) via `pipeline.triage_star` (`scripts/triage.py`); signals per star from `pipeline.candidate_rows` and the cutoff from `pipeline.null_cutoffs`, identical for real and upside-down data (`scripts/analyse.py`). Scripts adapted from TTS-0134 (period range, cutoff file version and fake-planet ranges changed) |
| Known-object lists | TOI and CTOI lists fetched 2026-12-01T07:17Z, SPOC TCEs (file date 2026-11-26) and Planetary Systems table (2026-12-01T22:49Z) from the toolkit cache (`data/known_lists_fetched.json`); period ratios n/m up to 10. The batch screen re-read the live TOI/CTOI lists at 2026-12-02T02:48Z |

Search about 10 minutes on 4 cores (most of these stars have one or a few sectors), 40 fake planets alongside,
vetting tests about 5 minutes.

## What happened (numbers from `numbers.json`, `data/nasa_match.json`, `data/injections.json`)

1. **Noise baseline (upside-down run, same stars):** 131 upside-down peaks above score 8 were vetted; none passed
   every other test. So the frozen cutoffs stand (12.0 per-season, 14.86 all-data).
2. **Above the cutoff:** 13 signals, one per star on 13 stars (173 real peaks vetted).
   - 3 match a NASA 2-minute detection (SPOC TCE): TIC 458161740 (0.790 d), TIC 366517491 (0.643 d) and
     TIC 359312795 (0.625 d). They are TCEs but not TOIs; all three also fail the flatness test (and two the
     secondary-eclipse test), so they would not pass on their own either.
   - 10 are new to the lists the toolkit reads. **None passed every cheap test**; every one failed two or more.
     First failures: secondary eclipse 5, light not flat between dips 4, odd and even dips differ 1.
3. **NASA's signal versus ours.** NASA's numbers only chose the stars; here is what the toolkit made of each
   star's NASA signal (the planet-like one that passed the screen):

| Pool row | Star | NASA period (d) | NASA size (Earth radii) | Toolkit peak at NASA's period | Toolkit's top signal above the cutoff |
|---|---|---|---|---|---|
| 5 | TIC 138689713 | 0.5451 | 4.8 | 0.5452 d, score 31.1 | same; fails flatness, spin, seasons |
| 13 | TIC 123644104 | 3.4415 | 4.7 | 3.4347 d, score 108.1 | 3.4414 d; fails secondary eclipse, flatness, spin |
| 43 | TIC 458161740 | 0.7905 | 3.3 | 0.7903 d, score 117.2 | same; SPOC TCE; fails secondary eclipse, flatness |
| 65 | TIC 446497967 | 0.6346 | 3.3 | 0.6347 d, score 25.2 | same; fails secondary eclipse, flatness, seasons, size, duration |
| 76 | TIC 245050667 | 5.6389 | 5.1 | not among the search's peaks | nothing above the cutoff |
| 85 | TIC 419410153 | 0.5018 | 2.7 | not among the search's peaks | nothing above the cutoff |
| 100 | TIC 86733143 | 9.0625 | 4.2 | not among the search's peaks | nothing above the cutoff |
| 117 | TIC 366517491 | 0.6426 | 3.8 | 0.643 d, score 108.7 | same; SPOC TCE; fails secondary eclipse, flatness |
| 141 | TIC 394502975 | 1.233 | 3.4 | 0.6167 d (half), score 98.1 | 1.2334 d; fails secondary eclipse, flatness, spin |
| 144 | TIC 419932777 | 7.6551 | 3.0 | 22.91 d (3x), score 11.7 | 17.34 d, 6% deep, one dip dominates; fails odd/even, size and more |
| 145 | TIC 299494754 | 1.597 | 5.8 | 1.5971 d, score 152.8 | same, 2% deep; fails secondary eclipse, flatness, spin, size (an eclipsing pair; NASA's strongest signal here is 25 Earth radii) |
| 160 | TIC 359312795 | 0.6253 | 1.5 | 0.6254 d, score 80.8 | same; SPOC TCE; fails flatness, duration |
| 178 | TIC 439782324 | 0.6482 | 3.6 | not among the search's peaks | 0.8523 d, 4% deep; fails flatness, size (NASA's strongest signal here is a 36-Earth-radius eclipse at 0.852 d) |
| 197 | TIC 27424662 | 1.3975 | 4.3 | 1.3976 d, score 20.6 | same; fails flatness, spin, size, duration |
| 237 | TIC 257048637 | 11.8634 | 2.6 | not among the search's peaks | nothing above the cutoff |
| 294 | TIC 55453391 | 56.5764 | 2.9 | not among the search's peaks | nothing above the cutoff |
| 344 | TIC 167008868 | 49.4511 | 4.8 | 98.58 d (2x), score 7.5 | nothing above the cutoff |
| 345 | TIC 418810265 | 3.1227 | 5.9 | 3.1227 d, score 197.8 | 3.1251 d, 2% deep; fails secondary eclipse, flatness, size (NASA's strongest signal: 24 Earth radii) |
| 400 | TIC 229607538 | 40.2878 | 4.8 | not among the search's peaks | 0.7336 d; fails flatness, spin, consistency, duration |

   So 11 of the 19 NASA signals were picked up again (within 1%, or at half, twice or three times the period),
   and 8 were not among the toolkit's top peaks. Three of the 19 stars (TIC 299494754, 439782324, 418810265)
   passed the screen only because NASA's report also lists a smaller leftover signal beside a much larger
   eclipse: those are eclipsing pairs, not planet hosts.
4. **Fake planets (40 planted, 1-4 Earth radii, 0.5-30 d, `scripts/inject_run.py`, seed 2137):** 8 of 40 found
   above the cutoff (95% range 10-35%), 2 also passed every cheap test (1-17%); 4 more were matched below the
   cutoff. That is far lower than in earlier slices (for example 29/35 found in TTS-0134). Two likely reasons,
   neither measured separately here: most of these stars have only one or a few sectors of 10-minute or 200-second
   full-frame data, and they were chosen for already having a strong dip or eclipse, which takes the search's top
   slots and hides a second, planted signal. Found fakes failed: flatness 3, secondary eclipse 2, one-dip-dominates 1.

## What a negative here means (and doesn't)

The search and tests together keep only about one in five planted small planets on these stars, so a clean
negative on this batch is weak evidence that nothing is there. NASA's automatic search logged all 19 signals,
but none was ever listed as a candidate, and the toolkit's tests agree with that for every signal it found again.
The 8 NASA signals the toolkit did not find again were not tested at all here (`not measured`), not ruled out.

Per-star results are in the shared verdicts table, sample `nasa-leftovers-b1` (run ids
`2026-12-02_nasa-leftovers-b1_3e0f1f` real, `..._38659d` upside-down, `..._877604` fake planets).

## Suggested test improvements

- **A star's own strong signal may hide a second one (hunch).** 32 of 40 planted planets were not found above the
  cutoff and 28 of those were not among the search's top peaks at all, including deep ones (TIC 394502975 at 3.20 d,
  1,508 ppm; TIC 419410153 at 3.70 d, 1,979 ppm; TIC 167008868 at 7.35 d, 1,187 ppm), all on stars that already
  carry a strong signal. The search keeps 6 peaks and masks up to 3 rounds; on stars chosen for having a strong
  dip, those slots may all go to the star's own signal and its aliases. This run cannot separate that from the
  short data, so it is a hunch: the cost of masking more would be more upside-down peaks to vet (not measured
  here). Source: `data/injections.json`, `data/search.jsonl.gz`.
- **The batch screen (not a vetting test) lets in eclipsing pairs through their leftover signals (clear; selection
  only).** 3 of the 19 chosen stars had a NASA signal of 24-36 Earth radii (an eclipse) and were chosen for a small
  second signal beside it. Requiring every NASA signal on the star to be planet-sized, or skipping stars whose
  strongest signal is over 6 Earth radii, would have skipped 3 of 19 stars (16%) and dropped no
  signal that passed the tests here (none did). This only changes which stars are searched, never a verdict; it is logged for the
  coordinator, not changed in this run.
