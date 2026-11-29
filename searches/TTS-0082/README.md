# TTS-0082: planets around A and F stars, northern continuous-viewing zone, slice 2 (clean negative, low sensitivity)

**In plain words:** no new candidate. We searched the next 48 hot, fast-spinning stars (A and F types,
6,600-10,000 K, T mag 8.1-8.7) near the north ecliptic pole for planets crossing in front of them on orbits from
half a day to 400 days. TESS watched each star for about 39 sectors (roughly three years). No signal passed
every cheap check. 23 signals failed only the "light wavy between dips" check, which is known to be too strict
(a fix is being made), so they are **held for re-check** rather than ruled out. 20 of those 23 show up just as
strongly in the upside-down copy of the same light curve, which is what the star's own pulsation looks like
and not what a dip looks like. As in slice 1, the pulsations hide all but fairly large planets.

Run 29 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as one of two extra discovery hunts he asked
for (ledger line "Planets around A and F stars slice 2"). Verdict rows: sample `af-dwarfs-north-cvz` in the
shared verdicts table, runs `2026-11-29_af-dwarfs-north-cvz_358c57` (real), `_d4e3a1` (upside-down) and
`_08564f` (fake planets).

## What was searched

| | |
|---|---|
| Sample | the same 144-star list as [TTS-0078](../TTS-0078/) (TIC Teff 6,500-10,000 K, log g >= 3.8, T mag <= 9, within 8° of the north ecliptic pole; `data/sample.csv`) |
| This slice | rows 49-96 by brightness, **48 stars** (`data/list_all.csv`, T mag 8.06-8.66). All 48 have TESS-SPOC full-frame light curves (`data/fetch.csv`, median 39 sectors, 35-43). The last 48 (`data/not_yet_searched.csv`) are queued as slice 3 |
| Earlier searches | none of the 48 had a repeating-dip search before (one has an eclipse-timing screen row, `etv-ncvz-sband-ebs`) |
| Periods | 0.5-100 days on the per-season score, 0.5-400 days on the all-data score (toolkit default) |
| Method | shared toolkit `tools/transit` on main `6986947`, gates `calibration/periodic_gates_v6.yaml` (unchanged), the same scripts as TTS-0078. Every peak above the frozen per-season floor (12.0) was vetted, real and upside-down alike |
| Known-object lists | TOI list fetched 2026-11-29T05:59:14Z, CTOI list 2026-11-29T05:59:16Z, SPOC TCEs (file date 2026-11-26T02:54:23Z), NASA confirmed planets and T16 (toolkit defaults), period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json` and `data/injections.json`)

1. **Noise baseline (upside-down copy, the same 48 stars, the same code):** 323 upside-down peaks vetted; none
   passed every gate except the search score, so the cutoffs stay at the frozen values (12.0 per season,
   14.86 all data).
2. **Above the cutoff:** 110 separate signals on 38 stars. 38 match a known TESS signal (on 24 stars; most of
   these stars have SPOC detections at their pulsation periods). **72 are new (on 26 stars) and none passed every
   cheap gate.** First check failed: light wavy between dips (G1_oot) 42, second eclipse 24, odd/even dips
   differ 5 (all at 100-400 days), too weak 1.
3. **Held for re-check (failed only the light-wavy check G1_oot): 23 signals on 14 stars**, all at 0.51-1.21 days,
   0.004-0.055% deep. The light between dips scored 59-354 on that check against a pass mark of under 3, so
   they are nowhere near passing. 20 of the 23 have a signal at the same period (within 0.2%) in the
   upside-down copy, so they are the star's own regular brightening and dimming rather than dips. The 3 without an
   upside-down twin are TIC 219785910 at 1.0086 d, TIC 258803900 at 0.5272 d and TIC 219099369 at 0.5518 d; all
   three stars also carry other pulsation-like signals. These rows stay recorded as G1_oot fails in the
   verdicts table; when the G1_oot fix lands they should be vetted again with it.
4. **Known signals:** the only TOI on these 48 stars is TOI-2098.01 on TIC 356700488 (a single dip, 231 ppm,
   disposition PC, no period); a repeating-dip search is not built to find a lone dip, so missing it says
   nothing either way.
5. **Fake planets (24 planted, `data/injections.json`):** realistic limb-darkened transits (`inject.physical_draw`),
   1-6 Earth radii, 0.5-50 days, on random slice stars. **11 found above the cutoff** (46%, 95% range 28-65%) and
   **5 passed the gates** (21%, 9-40%). Found but rejected: light wavy between dips 5, second eclipse 1.

| Fakes | Planted | Found | Passed the gates |
|---|---|---|---|
| 1-2 Earth radii | 11 | 2 | 1 |
| 2-4 Earth radii | 10 | 6 | 2 |
| 4-6 Earth radii | 3 | 3 | 2 |
| 0.5-3 days | 12 | 7 | 3 |
| 3-10 days | 4 | 1 | 1 |
| 10-50 days | 8 | 3 | 1 |

No survivor reached the deep tests, so TRICERATOPS was not run (AGENTS.md: it runs on survivors only).

## What this means

A clean negative with low sensitivity, like slice 1: on pulsating A and F stars the unchanged gates mostly
measure the pulsation, not the dip. Slices 1 and 2 together give 7 of 48 fakes passing the gates (15%, 95% range
7-27%). A pulsation-removal step before the search would need a testing-flow PR with the deep scorecard (logged
in the ledger's findings after TTS-0078). "Nothing found" here is not evidence that these stars have no planets.

## Re-running

`scripts/` (see `provenance.json` "how"); set `TT_TOOLS=<repo>/tools`, `TT_MODEL`, `NUMBA_NUM_THREADS=1`, and run
them in a work folder holding `list_all.csv` and `fetch_slice.csv` (a copy of `fetch.csv`). `sample.py` is the
TTS-0078 sample query, kept for reference. Light curves come through the shared cache (`lccache`);
`scripts/mastpatch.py` routes downloads through MAST's download API (same files). Search and vetting outputs are
in `data/*.jsonl.gz`.
