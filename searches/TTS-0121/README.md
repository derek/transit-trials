# TTS-0121: small planets around red dwarfs near the north ecliptic pole, re-searched with today's toolkit, slice 3 (no candidate)

**In plain words:** we searched the next 16 red dwarfs from planet run 1 ([TTS-0003](../TTS-0003/), 25 Nov 2026)
again, this time with the shared toolkit (DIPLO) and today's frozen vetting tests. **No candidate.** Four stars had
signals above the noise bar. Three of them are already on NASA's lists: TIC 233738446 is a known community planet
candidate (CTOI 233738446.01, 14.36 days), and TIC 233532220 and TIC 441734910 have periods NASA's own pipeline
already flagged. The one new signal, on TIC 341839832 at 145 days, rests on three dips that do not match each other:
the odd and even dips differ in depth, one dip carries most of the signal, and it is not seen in more than one
season. That points to a stray brightness change, not a planet. The search found all 10 planted fake planets, and
the tests kept 9 of them.

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`mdwarfs-nep-rerun-s3` in the shared verdicts table (runs `2026-12-01_mdwarfs-nep-rerun-s3_06e40f` real,
`_42d054` upside-down, `_fb28e4` fake planets).

## What was searched

| | |
|---|---|
| Sample | 16 stars (`data/sample.csv`): the next 16 brightest (T mag 11.44-11.66, 3,300-3,870 K, 0.27-0.57 Sun radii) of the red dwarfs near the north ecliptic pole with 20+ TESS sectors that planet run 1 searched; the first 16 rows of [TTS-0118](../TTS-0118/)'s `data/not_yet_searched.csv`. None had been searched by a later toolkit search (verdicts table checked before the run) |
| Not searched yet | 289 stars, `data/not_yet_searched.csv` (brightest first) |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 16 of 16 searched, 0 unmeasured, 0 search or gate errors |
| Method | Same scripts as [TTS-0118](../TTS-0118/) (DIPLO 0.2.0 from `requirements.lock`), changed only in sample name, folder and the fake planets' seed (121). Frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-12-01T07:17:51Z, CTOI 2026-12-01T07:17:52Z, NASA confirmed planets 2026-11-30T22:11:59Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Run time | install ~2 min; search 26 min (10:49-11:15 UTC, 4 processes, fakes alongside); gates 11 min (11:16-11:27 UTC); whole run ~50 min |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 16 stars, the same code):** 152 upside-down peaks vetted. The best
   upside-down signal passing every other gate scored 10.85 (TIC 359388110, 10.17 d), below the frozen cutoffs
   (12.0 per season, 14.86 all data), which stand.
2. **Above the cutoff:** 29 real search rows, which are 9 separate signals on 4 stars (the rest are copies at related
   periods). 8 of the 9 match a period already on NASA's lists:
   - TIC 233738446, 14.36 d, about 8,400 ppm deep: the known community planet candidate CTOI 233738446.01, also
     found many times by NASA's pipeline. Our search finds it easily (score 554). Not ours to claim.
   - TIC 233532220 (113.2 d, 90.0 d) and TIC 441734910 (248.9 d, 70.6 d, 1.36 d): periods NASA's pipeline has
     already listed for these stars (SPOC TCEs).
3. **The one new signal** is not on NASA's lists and fails the cheap checks:

| Signal | Period | Depth | Score | Failed checks |
|---|---|---|---|---|
| TIC 341839832 | 144.88 d | 3,013 ppm | 15.7 (all data) | odd and even dips differ (G1_oe 4.57 vs < 3), one dip carries most of the signal (G1_single 0.62 vs < 0.5), not seen in more than one season (G1_seasons 0.11 vs > 2) |

Its copy at 159.1 d rests on only two dips (G2_ntr). Three dips that disagree in depth and come from one season are
the usual sign of a few separate brightness glitches lining up by chance, not a planet. No deep tests, TRICERATOPS or
literature look-up were run; NASA's full-frame report was not checked (nothing here is claimed as new). Real
signals between the cutoffs: none passing every other gate.

## How sensitive the search is (fake planets, `data/injections.json`)

10 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 1-4 Earth radii,
1-30 days, sized for red dwarfs) planted into these stars' own light curves and run through the same search and
gates (seed 121).

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 10 | 10 (95% range 72-100%) | 9 (60-98%) |
| 1-2 Earth radii | 5 | 5 (57-100%) | 5 (57-100%) |
| 2-4 Earth radii | 5 | 5 (57-100%) | 4 (38-96%) |

The smallest fake, 1.20 Earth radii at 18.2 days (676 ppm), was found with a score of 28.8. The one fake the tests
lost was a 2.17 Earth radius planet at 1.08 days on TIC 441734910 (score 671): it failed the flatness test (G1_oot),
the light around the dip not being flat enough. That star also carries several NASA-listed signals of its own.

## Suggested test improvements

none. (The one fake lost to the flatness test G1_oot adds 1 of 10 to the existing ledger finding on that gate; a
single loss is inside the 95% range and is not a new weakness.)
