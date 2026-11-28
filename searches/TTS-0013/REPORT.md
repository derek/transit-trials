# Shared search toolkit: validation (26 Nov 2026)

**In plain words:** every future transit search in this project now runs one shared, tested piece of
code, `tools/transit` ([docs/TOOLKIT.md](../../docs/TOOLKIT.md)). This folder holds the checks
that the toolkit works. It re-finds the project's two candidates, it rejects the two known false
positives, and it finds more known planets than the old code did. It also says how long each step
takes. Every number here is recomputed from the raw files by `scripts/build_numbers.py` into
[numbers.json](numbers.json).

## Did everything pass?

| Star | What it is | Should | Result | Why |
| --- | --- | --- | --- | --- |
| TIC 38699429 | the project's 11.7-day candidate | be found, not ruled out | **Correct.** Found; no test rules it out | Pixels put the dip on the target; density matches; LEO-Vetter passes. The shape test is *not measured*: the standard light curve is too noisy for this faint star (the paper's own PSF photometry did rule out a larger body). So the toolkit does not give it an automatic pass, which is the honest outcome. TRICERATOPS false-positive probability 0.34 in this run (0.11 in an earlier run today; 0.075 in the paper with its own photometry). It is a random simulation, so it varies. It needs < 0.015 to validate, and a higher value is not a rejection. |
| TIC 193980106 | the single-dip candidate (sector 83) | pass | **Correct.** Passes every test | The dip sits on the target in the pixels. |
| TIC 278139343 | known background eclipsing binary | be rejected | **Correct.** Rejected 3 ways | The dip is on a G 19.0 star 23.3″ away (the same star found before); the dip's shape implies density 1.4 vs the star's 5.5 (solar units); LEO-Vetter flags it. |
| TIC 353875121 | known false positive | be rejected | **Correct.** Rejected 3 ways | The dip is on a G 17.2 star 25.5″ away; it is grazing (b 1.3) with density 0.3 vs 10.3; LEO-Vetter flags it. |

Both known false positives are already NASA TCEs, so the toolkit's "already known" check stops them first;
for this test they were sent through the expensive tests anyway, which reject them on their own. Source:
[known_answers/summary.json](known_answers/summary.json).

**Null runs (the same search on upside-down light curves, where every "dip" is noise):**

- Repeating dips: 500 red dwarfs from run 2. Only 1 of the 395 upside-down signals that were vetted
  got through all the other screens: one at 28.6 days with an all-data score of 14.86. That sets the
  new cutoffs in `calibration/periodic_gates_v4.yaml`: 12.0 for the per-season score (nothing
  upside-down passed the screens above 12) and 14.86 for the all-data score. *Pass*: these are the
  noise ceilings, by construction.
- Single dips: the null was re-run with the corrected gates. After every gate, including the asteroid
  check, the strongest upside-down dip scored 30.93 for dips under 6 hours and 11.03 for dips of 6
  hours or longer. These are the cutoffs in `calibration/single_transit_gates_v2.yaml`. *Pass.*
- Caveat: 500 stars is a sample. In a search of N stars, expect about N / 500 upside-down signals at
  these cutoffs. Every new search must run its own null on its own full sample (process guide step 4).

**Test suite:** the whole repository suite passes (232 tests on 26 Nov, 6 skipped for optional packages), and the toolkit's tests also pass in a clean install with the pinned versions and no network. That includes a
planted fake for every gate and deep test, and a check that switching each gate off lets its fake
through. It now runs on every pull request (`.github/workflows/ci.yml`).

## Known planets: 16 of 24 found (the old search found 12)

The 20 stars from run 2 host 24 known TOIs. The toolkit's search scores 16 of them above the new
cutoffs ([data/toi_recovery.csv](data/toi_recovery.csv)). The old code found 12. The new finds
include 35- and 32-day planets, which the old search was blind to.

Why each of the 8 missed TOIs was missed:

| TOI | Period | NASA's signal-to-noise | Why it was missed | Expected? |
| --- | --- | --- | --- | --- |
| 2267.01, .02, .03 | 3.50, 2.03, 2.29 d | 10.7, 7.8, 7.2 | The star rotates every 0.70 days, and its starspots make a brightness wobble much stronger than these three small planets. The search locks onto the spot signal and its multiples (3.47 d is 5 × 0.69 d). | Yes, for this design. Fast rotators need the spot signal filtered out first. That is listed as a known limit. |
| 2441.02 | 5.55 d | 7.9 | A second, weaker planet. After the stronger planet (12.89 d, found) is masked, it is not among the top peaks. | Yes: at the detection limit. |
| 4572.02 | 8.68 d | 7.9 | The same pattern: a weak second planet next to a found one (13.48 d). | Yes: at the detection limit. |
| 5716.01 | 6.77 d | 8.0 | Faint star (T 13.1) with a shallow, short dip. Its peak is lost among noise peaks. | Yes: at the detection limit. |
| 6714.01 | 4.77 d | 7.1 | Faint star (T 14.6). | Yes: below a reliable limit. |
| 7709.01 | 20.92 d | 10.4 | **Not expected.** Folding our own light curve at NASA's period shows the dip clearly (1,960 ppm, signal-to-noise about 12, all 17 transits). But on this star the whole search spectrum is noisy, so the dip's search score is only 4. | No. Listed as an open issue to investigate. |

## Single dips: more planted dips survive

600 fake dips were planted in real light curves at random times ([data/single_inject_summary.csv](data/single_inject_summary.csv)).
The share that passes every gate and the cutoff:

| Dip depth | Old gates (v1) | Toolkit (v2) |
| --- | --- | --- |
| 500-1,000 ppm | 0% | 0.7% |
| 1,000-2,000 ppm | 0% | 8.2% |
| 2,000-4,000 ppm | 6.7% | 30.6% |
| 4,000-10,000 ppm (Saturn-size) | 39.8% | 43.8% |

Two gate bugs were fixed: one gate measured the noise wrongly, and another checked a window that
included the dip itself. Long dips also got their own cutoff. Most of the remaining losses are dips
that landed in bad data (gaps, sector edges, scattered light), which the gates reject on purpose.
Saturn-size completeness is still under half, mostly for that reason.

Two real long dips (6 h or more) pass every gate and the long-dip cutoff. They have not been vetted.
They are leads for the next wider single-dip search, not candidates: TIC 390606756 (score 13.25,
15 h, BTJD 1931.59) and TIC 88096786 (12.11, 15 h, BTJD 1897.01)
([data/single_long_pass.csv](data/single_long_pass.csv)).

## How long does each candidate take?

Measured on this cloud machine (4 cores), one star at a time, light curves already in the shared cache
([known_answers/timing.json](known_answers/timing.json)):

| Stage | Time | Notes |
| --- | --- | --- |
| 1. Data (from cache) | 1-2 s per star | a first download from MAST adds roughly 10-60 s |
| 2. Search | 0.5 s (single dips) to 9-22 s (repeating, 10-40 sectors) per star | |
| 3. Cheap gates (vetting, known-object match, SkyBoT for single dips) | 3-11 s per star | |
| 4. Deep tests without TRICERATOPS | 26 s (single dip) to 7-8 min per candidate | almost all of it is the pixel test (6-7.5 min for 22-43 sectors); fit + shape 0.5-1.5 min; LEO-Vetter 3-5 s |
| 4b. TRICERATOPS | 5-39 min per candidate (5, 11, 39) | grows with the number of neighbouring stars; the slowest was the crowded field of TIC 278139343 |
| 5. Verdicts | under 1 s | |
| 6. Report (REPORT.md, results.json, figure, case.yaml) | under 1 s | |

**Per candidate, start to finish:** about **8 minutes** for a repeating-dip candidate without
TRICERATOPS, and **13 to 47 minutes** with it (median about 19). A single dip takes about **30
seconds** (TRICERATOPS and LEO-Vetter are not run on single dips). The search over a whole sample is
separate: 10-25 s per star, so about 10-25 hours of computer time for 4,000 stars, or 3-6 hours split
over 4 processes. Only the few signals that survive the cheap gates reach the expensive tests.

## Bugs the known answers caught (all fixed, each with a test)

1. **Pixel test, faint target:** the image alignment centred on a brighter neighbour 2 pixels away,
   so TIC 38699429's dip was placed on a star 59″ away. Alignment now uses all the bright stars at once.
2. **Pixel test, crowded field:** with 180 catalogued stars in the cutout, the alignment fit fell
   apart (TIC 193980106). It now uses only the 25 brightest stars, with no negative brightness.
3. **Shape test:** "a larger body fits about as well" was treated as a fail, so two runs of the same
   star flipped between fail and not measured on noise. It now fails only when the data actually
   prefer a larger body or a V shape, by a clear margin (`calibration/deep_tests_v2.yaml`). An
   in-between result is *not measured*, which still blocks a pass.
4. **Duplicates:** the same signal found by both search scores got two sets of expensive tests. It
   now gets one.
5. **Known false positives** are already flagged by NASA (TCEs), so the "already known" check stopped
   them before the expensive tests. The known-answer run now sends them on anyway, to show the deep
   tests reject them on their own.

## Files

- `scripts/`: `known_answers.py` (the full chain on the four stars; a worked example for new searches),
  `ci_known_answers.py` (the weekly CI job), `periodic_triage.py` and `periodic_cutoffs.py` (null and
  TOI recovery), `single_validate.py` and `single_asteroid_pass.py` (single-dip null and injections),
  `build_numbers.py` (numbers.json).
- `data/`: null and TOI search and triage output (`*.jsonl.gz`), `periodic_cutoffs.json`,
  `toi_recovery.csv`, single-dip events, asteroid checks and injections, and the star lists
  (`null500.csv`, `toi_hosts.csv`, `run2_tois.csv`).
- `known_answers/`: one case folder per signal (REPORT.md, results.json, fold.png), `summary.json`,
  `timing.json`.
- Bulk light curves are not committed. They come back through `lccache` on any rerun.
- The verdict rows for this run are in the shared verdicts table (sample `toolkit-validation-2026-11-26`).
- The case folders in `known_answers/` show TRICERATOPS above 0.015 as "FAIL". After this run it was relabelled *info* ("not validated"), because it never rules a signal out. The verdicts table already has *info*.
