# TTS-0118: small planets around red dwarfs near the north ecliptic pole, re-searched with today's toolkit, slice 2 (no candidate)

**In plain words:** we searched the next 16 red dwarfs from planet run 1 ([TTS-0003](../TTS-0003/), 25 Nov 2026)
again, this time with the shared toolkit (DIPLO) and today's frozen vetting tests. **No candidate.** Only one signal
stood out from the noise, on TIC 219751364 at 399 days, and it rests on a single dip about one TESS year apart from
nothing else: it fails three cheap checks (only one dip, not seen in more than one season, light not flat around it).
That is the usual sign of an instrument drift lining up with TESS's yearly return to this patch of sky, not a planet.
The search found all 10 planted fake planets, and the tests kept all 10.

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`mdwarfs-nep-rerun-s2` in the shared verdicts table (runs `2026-12-01_mdwarfs-nep-rerun-s2_8edb40` real,
`_0296ef` upside-down, `_c36511` fake planets).

## What was searched

| | |
|---|---|
| Sample | 16 stars (`data/sample.csv`): the next 16 brightest (T mag 10.99-11.43, 3,290-3,880 K, 0.37-0.60 Sun radii) of the red dwarfs near the north ecliptic pole with 20+ TESS sectors that planet run 1 searched; the first 16 rows of [TTS-0116](../TTS-0116/)'s `data/not_yet_searched.csv` |
| Not searched yet | 305 stars, `data/not_yet_searched.csv` (brightest first) |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 16 of 16 searched, 0 unmeasured, 0 search or gate errors |
| Method | Same scripts as [TTS-0116](../TTS-0116/) (DIPLO 0.2.0 from `requirements.lock`), changed only in sample name, folder and the fake planets' seed (118). Frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-12-01T07:17:51Z, CTOI 2026-12-01T07:17:52Z, NASA confirmed planets 2026-11-30T22:11:59Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Run time | install ~2 min; search 24 min (06:50-07:14 UTC, 4 processes, fakes alongside); gates 10 min (07:14-07:24 UTC); whole run ~50 min |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 16 stars, the same code):** 138 upside-down peaks vetted. The best
   upside-down signal passing every other gate scored 10.93 (TIC 198211976, 10.82 d), below the frozen cutoffs
   (12.0 per season, 14.86 all data), which stand.
2. **Above the cutoff:** 6 real search rows, which are 1 separate signal on 1 star (the others are copies of it at
   related periods). It is not on NASA's lists and fails the cheap checks:

| Signal | Period | Depth | Score | Failed checks |
|---|---|---|---|---|
| TIC 219751364 | 398.95 d | 4,043 ppm | 15.0 (per season) | only one dip (G2_ntr), seen in one season only (G1_seasons), light around it not flat (G1_oot 3.00 vs < 3); odd/even and dip consistency not measurable with one dip |

A period of 399 days is TESS's own one-year cycle: the telescope comes back to the same patch of sky each year, so a
brightness jump at one re-pointing can fold into a single "dip". With only one dip there is no repeat to check, so it
is not held for re-check. No deep tests, TRICERATOPS or literature look-up were run; NASA's full-frame report was not
checked (nothing here is claimed as new). Real signals between the cutoffs: none passing every other gate.

## How sensitive the search is (fake planets, `data/injections.json`)

10 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 1-4 Earth radii,
1-30 days, sized for red dwarfs) planted into these stars' own light curves and run through the same search and
gates (seed 118).

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 10 | 10 (95% range 72-100%) | 10 (72-100%) |
| 1-2 Earth radii | 7 | 7 (65-100%) | 7 (65-100%) |
| 2-4 Earth radii | 3 | 3 (44-100%) | 3 (44-100%) |

The smallest fake, 1.02 Earth radii at 1.35 days (635 ppm), was found with a score of 342; a 1.25 Earth radius
planet at 15.8 days (832 ppm) scored 62. With 20 or more sectors each, these stars are where the search is most
sensitive, though 10 fakes only bound the rate loosely.

## Suggested test improvements

none.
