# TTS-0130: small planets around red dwarfs near the north ecliptic pole, re-searched with today's toolkit, slice 5 (no candidate)

**In plain words:** we searched the next 16 red dwarfs from planet run 1 ([TTS-0003](../TTS-0003/), 25 Nov 2026)
again, this time with the shared toolkit (DIPLO) and today's frozen vetting tests. **No candidate.** Three stars had
signals above the noise bar. Two of those stars are already flickering on NASA's lists: TIC 233574265 repeats every
0.564 days and TIC 219807052 has a whole family of short rhythms (0.22-0.58 days), the pattern of a fast-spinning,
spotted star or a close pair of stars, not of a planet. The three new signals each fail at least one cheap check: one,
on the same star as the 0.564-day rhythm, shows a second dip between the main ones, one sits on light that is not
flat around the dip, and the third, a 1,700 ppm dip at 122 days on TIC 229943561, rests on essentially one dip. The
search found 8 of 10 planted fake planets, and the tests kept all 8.

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`mdwarfs-nep-rerun-s5` in the shared verdicts table (runs `2026-12-01_mdwarfs-nep-rerun-s5_3b52d5` real,
`_0bf7fb` upside-down, `_3eb6f4` fake planets).

## What was searched

| | |
|---|---|
| Sample | 16 stars (`data/sample.csv`): the next 16 brightest (T mag 11.86-11.96, 3,150-3,850 K) of the red dwarfs near the north ecliptic pole with 20+ TESS sectors that planet run 1 searched; the first 16 rows of [TTS-0128](../TTS-0128/)'s `data/not_yet_searched.csv`. Verdicts table checked before the run: none had been searched by any sample other than planet run 1 |
| Not searched yet | 257 stars, `data/not_yet_searched.csv` (brightest first) |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 16 of 16 searched, 0 unmeasured, 0 search or gate errors |
| Method | Same scripts as [TTS-0128](../TTS-0128/) (DIPLO 0.2.0 from `requirements.lock`), changed only in sample name, folder and the fake planets' seed (130). Frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-12-01T07:17:51Z, CTOI 2026-12-01T07:17:52Z, NASA confirmed planets 2026-11-30T22:11:59Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Run time | install ~2 min; search 22 min (20:50-21:12 UTC, 4 processes, fakes alongside); gates 12 min (21:12-21:24 UTC); whole run ~50 min |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 16 stars, the same code):** 144 upside-down peaks vetted. The best
   upside-down signal passing every other gate scored 10.71 (TIC 199713324, 3.42 d), below the frozen cutoffs
   (12.0 per season, 14.86 all data), which stand.
2. **Above the cutoff:** 25 real search rows (of 142 vetted), which are 12 separate signals on 3 stars. Nine match
   NASA's SPOC TCE lists (none is a TOI): TIC 233574265 at 0.5643 d (14 TCEs, two search rows) and seven sub-day
   periods on TIC 219807052 (0.55-0.81 d; NASA lists 32 TCEs on this star, most between 0.22 and 0.58 d). Many
   unrelated short rhythms on one 3,150 K star is the mark of spots on a fast-spinning star, or of light from a
   neighbour, not of a planet. Not ours to claim either way.
3. **The three new signals** are not on NASA's lists and each fails the cheap checks:

| Signal | Period | Depth | Score | Failed checks |
|---|---|---|---|---|
| TIC 219807052 | 1.270 d | 264 ppm | 32.3 | light around the dip not flat (G1_oot 37.4), not seen in more than one season (G1_seasons 1.33 vs > 2) |
| TIC 233574265 | 0.976 d | 449 ppm | 21.1 | second dip halfway between (G1_sec 28.4), light around the dip not flat (G1_oot 272), lines up with the star's spin (G1_rot), dip too long for the orbit (G4_dur 2.92) |
| TIC 229943561 | 121.97 d | 1,701 ppm | 15.2 | one dip carries most of the signal (G1_single 0.53 vs < 0.3) |

The first two sit on the same stars as the NASA-listed rhythms above and are most likely more of the same
variability. On TIC 229943561 (3,410 K, 0.29 Sun radii) NASA's pipeline lists long-period signals at 138.6, 354.9,
686.9 and 1,048.2 d, all with the dip's light centre 20-60 arcseconds off the star (more than a TESS pixel), which
points to a neighbouring star; our 122 d signal is not at any of those periods and rests on one dip, so it cannot be
tested as a repeating signal. No deep tests, TRICERATOPS or literature look-up were run (nothing here is claimed as
new).

**Below the cutoff:** the best real signals over 20 days that pass every quality gate scored 10.77 (TIC 233046489,
202.4 d) and 8.16 (TIC 229957585, 148.5 d), both well under the bar.

## How sensitive the search is (fake planets, `data/injections.json`)

10 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 1-4 Earth radii,
1-30 days, sized for red dwarfs) planted into these stars' own light curves and run through the same search and
gates (seed 130).

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 10 | 8 (95% range 49-94%) | 8 (49-94%) |
| 1-2 Earth radii | 4 | 2 (15-85%) | 2 (15-85%) |
| 2-4 Earth radii | 6 | 6 (61-100%) | 6 (61-100%) |

The two fakes missed were both small and slow: 1.44 Earth radii at 26.3 days on TIC 233690596 (692 ppm, no peak near
the planted period) and 1.10 Earth radii at 14.0 days on TIC 199713324 (308 ppm, peak score 9.0, under the cutoff).
Every fake that was found also passed every cheap gate.

## Suggested test improvements

none. (No fake lost to a gate; both misses were small planets below the noise bar, as expected for 300-700 ppm dips
with few crossings.)
