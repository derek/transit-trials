# TTS-0238: re-run of old flatness-only discards on DIPLO 0.13.0 (TTS-0088 re-vet set, slice 2 of 4)

**Result: no candidate. 28 of the 31 old signals on searched stars were found again and all 28 still fail the flatness
test (values 18.6 to 336 against a limit of 3); 3 were not found again; 6 sit on three stars already on published lists
and were not searched.** DIPLO 0.8.0's fairer flatness bar does not rescue any of them. Run 7 Dec 2026, 2:38-3:25 PM
Pacific, hourly run (re-run slot), queue file Q-0108.

## What this was
On 30 November, [TTS-0088](../TTS-0088/) re-measured old signals that an early version of the flatness test (`G1_oot`,
"is the light flat between dips?") had thrown out. DIPLO 0.8.0 (`periodic_gates_v10`) made the test less strict because
it was throwing out real planets. This run takes **stars 21 to 40 in file order** (37 signals on 20 stars, `data/old_signals.csv`)
of that set from `/mnt/project-files/hourly-searches/reruns/g1oot_only_signals.csv` (sample `revet-flatness-v7`).
Slice 1 was [TTS-0223](../TTS-0223/). The last slices (stars 41 to 73) stay in Q-0108. The pinned DIPLO is 0.13.0; its
newest cheap-test file is `periodic_gates_v11`, which is v10 with exact arithmetic and the same gates and cutoffs, so this
run used v10 as slice 1 did.

## How
- Pre-filter (`tools/prefilter.py`, `data/prefilter.csv`, `data/prefilter_sources.json`): 3 stars were already on published
  lists and were not searched (below). The other 17 are on no TOI, CTOI, known-planet, eclipsing-pair or Gaia DR4 transit,
  eclipsing-pair, dark-companion or wobble list. Six stars have a Gaia binary-star orbit (a flag only, the star is still
  searched; `known_binary` column): TIC 219899058 (579.9 d), 229775860 (5.978 d), 233576389 (2307 d), 233580734 (2893 d),
  229766985 (401.6 d), 233681149 (3.41 d). Of those, the last two are the listed stars.
  - TIC 229766985: TESS eclipsing-pair catalogue (Prsa+2022).
  - TIC 233681149: TOI 1340.01 and the Prsa+2022 eclipsing-pair catalogue.
  - TIC 239332587: TOI 4481.01 and NASA's confirmed planets of GJ 806 (0.926 and 6.64 d).
- Search from scratch, 0.5-400 days, DIPLO 0.13.0 (`scripts/srch.py`), each light curve and the same light curve turned
  upside down. TESS-SPOC light curves through `lccache` (shared cache first, MAST).
  **TIC 230129363 first failed with an input/output error reading the shared cache** (`packs/tic`, a storage hiccup, not
  a test result). It was searched and vetted again alone with the same scripts and merged in; no other search errors.
- Cheap vetting tests `periodic_gates_v10` on every peak, real and upside-down alike (`scripts/triage.py`: 188 real and
  200 upside-down peaks); cutoff from the upside-down run (`pipeline.null_cutoffs`, `scripts/analyse.py`), never below
  the frozen one.
- Old vs new for each old signal (`scripts/record_rerun.py` -> `data/old_vs_new.csv`): the strongest vetted peak within 1%
  of the old period, or half or double.
- 40 planted fake planets (1-4 Earth radii, 0.5-30 d, seed 2238) in these stars' own light curves
  (`scripts/inject_run.py`, `scripts/fakes.py` -> `data/fakes.json`, `scripts/fakes_tmag.py` -> `data/fakes_by_tmag.json`).
- The scripts ran in a scratch folder that is not kept; its outputs are here gzipped (`data/search*.jsonl.gz`,
  `data/triage*.jsonl.gz`, `data/inject.jsonl`).

## Old vs new (`data/old_vs_new.csv`)
| Old signals | Count | What happened |
|---|---|---|
| On the 17 searched stars | 31 | |
| Found again at the same period, still fail | 28 | flatness 18.6 to 336 (limit 3); 25 also fail the mirror test |
| Not found again among the vetted peaks | 3 | TIC 229738220 (4.934 and 5.832 d), TIC 229762720 (0.706 d): unmeasured, never a pass |
| On stars already listed, not searched | 6 | TIC 229766985, 233681149, 239332587 |

Three old signals fail **only** the flatness test now (TIC 219892705 at 5.929 d twice and 7.007 d: flatness 28.6 and 24.8
against 3, depth about 460 parts per million). They are not close; the star's wiggle between dips is many times the allowed
amount.

## The rest of the new search (`data/numbers.json`)
- No upside-down signal passed every other cheap test, so the cutoffs stayed at the frozen 12.0 (per-season score) and 14.86
  (all-data score).
- 46 real signals on 15 stars scored above the cutoff; 16 match a NASA automatic detection. Of the 30 others on 12 stars,
  **none passed every cheap test** (first failed test: flatness 19, second dip 9, odd/even 2). One fails only flatness
  even on v10: TIC 230129363 at 0.8752 d, a 12 parts-per-million wave (too small to be a transit on its own; flatness 19).
- Nearly all are periods under 1.5 days on bright, restless stars: the shape of spots and pulsation, not of a planet.

## Planted fakes (`data/fakes.json`, `data/fakes_by_tmag.json`)
- Found above the cutoff: 10 of 40 (25%, 95% range 14-40%); all 10 also passed every cheap test. Fakes of 2 Earth radii or more:
  7 of 21.
- By brightness (0.5 magnitude bins), every bin from TESS magnitude 7.0 to 9.0 found under 1 in 4 (1 of 5, 1 of 7, 0 of 12,
  1 of 7). These bins hold 12 of the 17 stars (TIC 219808429, 219865895, 229738220, 229762720, 229775860, 229784742, 230129363,
  230130277, 233051005, 233538482, 233580734, 233738926), so they are **unmeasured for this search**: "nothing found" holds
  only for TIC 219892705, 219899058 and 256299841 (bins 10.0-11.0, 7 of 9 found). TIC 233576389 drew no fakes.

## Verdicts table
Runs `2026-12-07_rerun-g1oot-revet-flatness-v7-s2_b96b04` (old signals, new tests), `_058647` (real screening) and `_de3045`
(upside-down). The old TTS-0088 rows were not superseded in this run: the old signals that fail only flatness are on stars
that also have other signals or were not searched again, and `vd.supersede` can pick only a whole star in a run. TRICERATOPS:
not needed (nothing survived).

## Hunch
Hunch: none this run. Like slice 1 (TTS-0223) and the earlier re-runs, the fairer flatness bar rescues nothing on these bright, restless
stars; most of the loss is stars too bright and noisy for the search to find planted planets (0-1 of 5 to 12 per bin).

## Suggested test improvements
none. (The cache read error on TIC 230129363 is an outage, not a test weakness; the star was searched again.)
