# TTS-0116: small planets around red dwarfs near the north ecliptic pole, re-searched with today's toolkit, slice 1 (no candidate)

**In plain words:** we searched again the 16 brightest red dwarfs from planet run 1 ([TTS-0003](../TTS-0003/), 25 Nov
2026), which used an early search method, this time with the shared toolkit (DIPLO) and today's frozen vetting tests.
**No candidate.** Six signals on 3 stars stood out from the noise; none is a NASA detection and none passes the cheap
vetting tests. Three are near one year long and rest on two or three dips, which is the usual sign of a slow
instrument drift rather than a planet; the other four, all on one star (TIC 232618367), fail the flatness check and
more. The search found all 10 planted fake planets; the tests kept 9.

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`mdwarfs-nep-rerun-s1` in the shared verdicts table (runs `2026-12-01_mdwarfs-nep-rerun-s1_6ddef3` real,
`_1d6ece` upside-down, `_35ee38` fake planets).

## What was searched

| | |
|---|---|
| Sample | 16 stars (`data/sample.csv`): the brightest (T mag 9.69-10.98, 3,300-3,900 K, 0.32-0.59 Sun radii) of the 348 red dwarfs near the north ecliptic pole with 20+ TESS sectors that planet run 1 searched. The run-1 list is the stars with `search.screened` rows in sample `planets-run1-mdwarfs-20sec` of the verdicts table, with their TIC data from [TTS-0018](../TTS-0018/)'s `already_searched_run1_run2.csv`; 11 already re-searched by a later toolkit search were left out (`scripts/pick.py`) |
| Not searched yet | 321 stars, `data/not_yet_searched.csv` (brightest first) |
| Why only 16 | Each star took ~5 minutes (real + upside-down) on one core: with 20-60 sectors of 2-minute data and a search out to 400 days, these are the longest records searched so far. 40 were picked; `scripts/stop_after4.sh` stopped each of the 4 search processes after 4 stars to fit the hour |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 16 of 16 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as [TTS-0113](../TTS-0113/) (DIPLO 0.2.0 from `requirements.lock`), changed only in sample name, source folder and the fake planets' sizes and periods (below). Frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-30T22:11:59Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`; the newest copies in the shared cache); period ratios n/m up to 10 |
| Run time | install ~2 min; pick ~5 min (verdicts table read); search 21 min (04:52-05:13 UTC, 4 processes, fakes alongside); gates 15 min (05:20-05:35 UTC); whole run ~55 min |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 16 stars, the same code):** 145 upside-down peaks vetted. The best
   upside-down signal passing every other gate scored 10.83 (TIC 1718018400, 4.89 d), below the frozen cutoffs
   (12.0 per season, 14.86 all data), which stand.
2. **Above the cutoff:** 11 real search rows, which are 6 separate signals on 3 stars. None is on NASA's lists, and
   none passed every cheap check:

| Signal | Period | Depth | Score | Failed checks |
|---|---|---|---|---|
| TIC 229589015 | 393.6 d | 902 ppm | 21.9 (all data) | only 2 dips (G2_ntr), odd/even not measurable, dips inconsistent (G1b) |
| TIC 233573905 | 396.6 d | 442 ppm | 16.4 (all data) | one dip dominates (G1_single), not seen in every season |
| TIC 232618367 | 206.6 d | 485 ppm | 16.2 (per season) | flatness (G1_oot 13.6), one dip dominates, inconsistent, not every season |
| TIC 232618367 | 5.875 d | 653 ppm | 12.1 (per season) | flatness (4.6), one dip dominates, inconsistent, not every season, dip length |
| TIC 232618367 | 0.8333 d | 312 ppm | 12.1 (per season) | second dip (G1_sec 6.1), flatness (18.0), one dip dominates, inconsistent, not every season |
| TIC 232618367 | 0.5417 d | 231 ppm | 12.4 (per season) | second dip (G1_sec 6.0), flatness (27.0), inconsistent |

The two signals near 394-397 days are close to TESS's own one-year cycle (it returns to the same patch of sky each
year), so a slow brightness drift that lines up with the yearly re-pointing looks like a "dip" seen two or three
times; neither has more than one or two dips that carry the signal. TIC 232618367's light is far from flat between
its "dips", and its two short periods show a second dip, the pattern of a spotted, spinning star or light from a
neighbour rather than a planet. None was held for re-check (each fails at least two checks), so no deep tests,
TRICERATOPS or literature look-up were run; NASA's full-frame report was not checked (nothing here is claimed as new).

## How sensitive the search is (fake planets, `data/injections.json`)

10 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, **1-4 Earth radii,
1-30 days**, sized for red dwarfs, unlike the 3-12 Earth radii used for subgiants) planted into light curves of stars
from the 40-star pick list and run through the same search and gates (seed 116). 20 were planned; the run was stopped
at 10 to fit the hour.

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 10 | 10 (95% range 72-100%) | 9 (60-98%) |

The one fake the gates stopped (2.8 Earth radii, 1.81 d, TIC 359313701) failed the spin check G1_rot first: its
period is close to the star's own spin. The smallest fake, 1.2 Earth radii at 18.6 d (437 ppm), was found with a score
of 84. With 10 to 60 sectors each, these stars are where the search is most sensitive.

## Suggested test improvements

none (one fake lost to the spin check is a single case, within the range of earlier runs).
