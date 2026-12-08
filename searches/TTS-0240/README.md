# TTS-0240: re-run of old flatness-only discards on DIPLO 0.13.0 (TTS-0088 re-vet set, slice 3 of 4)

**Result: no candidate. 28 of the 29 old signals on searched stars were found again and all 28 still fail the flatness
test (values 7.5 to 1,463 against a limit of 3); 1 was not found again (unmeasured); 7 sit on four stars already on
published lists and were not searched.** DIPLO 0.8.0's fairer flatness bar does not rescue any of them. Run 7 Dec 2026,
3:38-4:15 PM Pacific, hourly run (re-run slot), queue file Q-0108.

## What this was
On 30 November, [TTS-0088](../TTS-0088/) re-measured old signals that an early version of the flatness test (`G1_oot`,
"is the light flat between dips?") had thrown out. DIPLO 0.8.0 (`periodic_gates_v10`) made the test less strict because
it was throwing out real planets. This run takes **stars 41 to 60 in file order** (36 signals on 20 stars,
`data/old_signals.csv`) of that set from `/mnt/project-files/hourly-searches/reruns/g1oot_only_signals.csv` (sample
`revet-flatness-v7`). Slices 1 and 2 were [TTS-0223](../TTS-0223/) and [TTS-0238](../TTS-0238/); the last slice (stars 61 to
73) stays in Q-0108. The pinned DIPLO is 0.13.0; this run used `periodic_gates_v10` as the earlier slices did (v11 is v10
with exact arithmetic, same gates and cutoffs).

## How
- Pre-filter (`tools/prefilter.py`, `data/prefilter.csv`, `data/prefilter_sources.json`): 4 stars were already on published
  lists and were not searched: TIC 272230783 (CTOI 272230783.01), TIC 307210830 (TOI 175, the L 98-59 planets), TIC 332064670
  (TOI 1773.01, 55 Cnc planets) and TIC 352617553 (Wolf 1069 planet). The other 16 are on no list the pre-filter reads.
  Two of them have a Gaia binary-star orbit (a flag only; the star is still searched): TIC 258803900 (2,694 d) and TIC 357596800
  (2,276 d); neither period matches a signal here. All Gaia lists answered (Heidelberg copy and the cached lists of 6 Dec).
- Search from scratch, 0.5-400 days, DIPLO 0.13.0 (`scripts/srch.py`), each light curve and the same light curve turned
  upside down. TESS-SPOC light curves through `lccache` (shared cache first, MAST). No search errors.
- Cheap vetting tests `periodic_gates_v10` on every peak, real and upside-down alike (`scripts/triage.py`: 205 real and 195
  upside-down peaks); cutoff from the upside-down run (`pipeline.null_cutoffs`, `scripts/analyse.py`), never below the frozen one.
- Old vs new for each old signal (`scripts/record_rerun.py` -> `data/old_vs_new.csv`): the strongest vetted peak within 1% of
  the old period, or half or double.
- 40 planted fake planets (1-4 Earth radii, 0.5-30 d, seed 2240) in these stars' own light curves (`scripts/inject_run.py`,
  `scripts/fakes.py` -> `data/fakes.json`, `scripts/fakes_tmag.py` -> `data/fakes_by_tmag.json`).
- The scripts ran in a scratch folder that is not kept; its outputs are here gzipped (`data/search*.jsonl.gz`,
  `data/triage*.jsonl.gz`, `data/inject.jsonl`).

## Old vs new (`data/old_vs_new.csv`)
| Old signals | Count | What happened |
|---|---|---|
| On the 16 searched stars | 29 | |
| Found again at the same period, still fail | 28 | flatness 7.5 to 1,463 (limit 3); 14 fail only flatness, 14 also fail the mirror test |
| Not found again among the vetted peaks | 1 | TIC 316627328 (1.2914 d): unmeasured, never a pass |
| On stars already listed, not searched | 7 | TIC 272230783, 307210830, 332064670, 352617553 |

The closest to the bar is TIC 258054702 at 0.5833 d (flatness 7.5 against 3, depth about 420 parts per million), then TIC 273589987
at 0.719 d (25.9). Neither is near enough to pass.

## The rest of the new search (`data/numbers.json`)
- No upside-down signal passed every other cheap test, so the cutoffs stayed at the frozen 12.0 (per-season score) and 14.86 (all-data score).
- 79 real signals on 16 stars scored above the cutoff; 25 match a NASA automatic detection. Of the 54 others on 15 stars,
  **none passed every cheap test** (first failed test: flatness 39, second dip 15). Of them 38 of 39 flatness failures and 13 of 15 second-dip
  failures are periods under 5 days: the shape of spots and pulsation on restless stars, not of a planet.
- Twelve new rows fail only flatness even on v10 (for example TIC 342888849 at 1.52 and 1.80 d, TIC 300327482 at 0.73 to 1.25 d, TIC 278776948 at 4.92 and 8.49 d); all fail by a wide margin (`data/numbers.json`, `still_g1oot_only_on_v10`).

## Planted fakes (`data/fakes.json`, `data/fakes_by_tmag.json`)
- Found above the cutoff: 17 of 40 (43%, 95% range 29-58%); 14 of the 17 also passed every cheap test. Fakes of 2 Earth radii or more: 12 of 22.
- By brightness (0.5 magnitude bins), two bins found under 1 in 4: TESS magnitude 7.0-7.5 (0 of 7) and 8.5-9.0 (0 of 4). Those
  stars (TIC 323246150, 356735215, 258803900) are **unmeasured for this search**. TIC 316627328 drew no fakes. "Nothing found" holds
  for the other 12 stars, in bins that found 1 in 3 or more.

## Verdicts table
Runs `2026-12-08_rerun-g1oot-revet-flatness-v7-s3_56bea5` (old signals, new tests), `_2d3ebc` (real screening) and `_e61613`
(upside-down). The old TTS-0088 rows were not superseded: the old gate was not wrong for these stars, and `vd.supersede` can pick only a
whole star in a run. TRICERATOPS: not needed (nothing survived).

## Hunch
Hunch: none this run. As in slices 1 and 2, the fairer flatness bar rescues nothing; what is left looks like spots and pulsation on bright, restless stars.

## Suggested test improvements
none.
