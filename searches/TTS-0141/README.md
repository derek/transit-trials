# TTS-0141: small planets around red dwarfs near the north ecliptic pole, re-searched with today's toolkit, slice 6 (no candidate)

**In plain words:** we searched the next 16 red dwarfs from planet run 1 ([TTS-0003](../TTS-0003/), 25 Nov 2026)
again, with the shared toolkit (DIPLO 0.3.0) and today's frozen vetting tests. **No candidate.** Two stars had signals
above the noise bar. Both are already on NASA's automatic signal lists: TIC 219790149 repeats every 0.526 days, and
TIC 230120143, a very cool, small red dwarf (2,870 K, a fifth of the Sun's size), repeats every 0.756 days with a
second dip halfway between, the pattern of a spotted, fast-spinning star or a close pair of stars, not of a planet.
The one new signal, 4.16 days on TIC 230120143, is exactly 5.5 times that 0.756-day rhythm and fails the cheap checks
for that reason (an "echo" of the star's own rhythm, and light that is not flat around the dip). The search found 9
of 10 planted fake planets, and the tests kept 8 of those 9.

Run 2 December 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`mdwarfs-nep-rerun-s6` in the shared verdicts table (runs `2026-12-02_mdwarfs-nep-rerun-s6_cc64cd` real,
`_d4ae31` upside-down, `_cdc702` fake planets).

## What was searched

| | |
|---|---|
| Sample | 16 stars (`data/sample.csv`): the next 16 brightest (T mag 11.96-12.04, 2,870-3,830 K) of the red dwarfs near the north ecliptic pole with 20+ TESS sectors that planet run 1 searched; the first 16 rows of [TTS-0130](../TTS-0130/)'s `data/not_yet_searched.csv`. Verdicts table checked before the run: none had been searched by any sample other than planet run 1 |
| Not searched yet | 241 stars, `data/not_yet_searched.csv` (brightest first) |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 16 of 16 searched, 0 unmeasured, 0 search or gate errors |
| Method | Same scripts as [TTS-0130](../TTS-0130/), changed only in: DIPLO 0.3.0 (the current pin in `requirements.lock`) with the frozen cheap gates `calibration/periodic_gates_v8.yaml` (`gates.load('periodic_gates', 8)` also sets v8's keep-deep-dips cleaning switch in every process, as TTS-0139 did), sample name, folder and the fake planets' seed (141). Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-12-01T07:17:51Z, CTOI 2026-12-01T07:17:52Z, NASA confirmed planets 2026-12-01T22:49:30Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Run time | install ~2 min; search 22 min (05:50-06:12 UTC, 4 processes, fakes alongside); gates 14 min (06:12-06:26 UTC); whole run ~50 min |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 16 stars, the same code):** 145 upside-down peaks vetted. The best
   upside-down signal passing every other gate scored 9.98 (TIC 219868662, 6.75 d), below the frozen cutoffs (12.0
   per season, 14.86 all data), which stand.
2. **Above the cutoff:** 25 real search rows (of 133 vetted), which are 5 separate signals on 2 stars (the rest are
   copies of a stronger signal's dips, `dup_of`). Four match NASA's SPOC TCE lists (none is a TOI or CTOI):
   TIC 219790149 at 0.5255 d and 0.5265 d (two search modes of one rhythm), and TIC 230120143 at 0.7564 d and
   6.429 d. The 0.7564 d signal also shows a second dip halfway between (G1_sec), lines up with half the star's
   spin period of 0.378 d (G1_rot) and is too long for a planet's orbit (G4_dur): spots on a fast spinner or a close pair of stars.
   Not ours to claim either way.
3. **The one new signal** is not on NASA's lists and fails the cheap checks:

| Signal | Period | Depth | Score | Failed checks |
|---|---|---|---|---|
| TIC 230120143 | 4.1604 d | 1,273 ppm | 23.7 | light around the dip not flat (G1_oot 223), an echo of the star's spin (G1_echo: 11 x the 0.378 d spin period the toolkit measured, which is half the 0.7564 d rhythm), the typical dip is less than half as deep as the average one, so a few deep dips carry it (G1b_consistency 0.41 vs > 0.5), dip too long for the orbit (G4_dur 2.55) |

No deep tests, TRICERATOPS or literature look-up were run (nothing here is claimed as new).

**Below the cutoff:** no real signal over 20 days passed every quality gate (`real_long_best_below_cut` is empty);
the best upside-down long-period one scored 9.01 (TIC 219868662, 26.1 d).

## How sensitive the search is (fake planets, `data/injections.json`)

10 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 1-4 Earth radii,
1-30 days, sized for red dwarfs) planted into these stars' own light curves and run through the same search and
gates (seed 141).

- **Found above the cutoff: 9 of 10** (95% range 60-98%). **Also passed every cheap gate: 8 of 10** (49-94%).
- Small (1-2 Earth radii) planets at 1-5 days: 3 of 3 found and kept, including a 1.09 Earth-radius planet at
  3.14 d (1,085 ppm) on TIC 441804457.
- The one fake found but lost: a 2.2 Earth-radius planet at 22.4 d on TIC 230120143, the spotted 2,870 K star above,
  failed G1_oot (light around the dip not flat). That gate is already logged in the ledger as too strict on spotted
  stars.
- The one fake missed: a 3.0 Earth-radius planet at 24.9 d (7,229 ppm) on TIC 219790149, the star with the strong
  0.526 d rhythm. No peak within 1% of its period (or half, double) came out of the search at all. One trial, so it
  is only a hunch that the star's own strong rhythm hid it.

## Suggested test improvements

**None.** The two losses are one fake each (G1_oot on a spotted star, already in the ledger's findings list; and one
miss on a star with a strong short rhythm), too few to measure a weakness.

## Files

- `data/sample.csv`, `data/not_yet_searched.csv`: the stars searched and the ones left.
- `data/search.jsonl.gz`, `data/search_inv.jsonl.gz`: search output, real and upside-down.
- `data/triage.jsonl.gz`, `data/triage_inv.jsonl.gz`: cheap-gate results for every peak above SDE 8.
- `data/inject.jsonl`, `data/injections.json`: the fake planets and their summary.
- `numbers.json`: every number quoted above. `provenance.json`: code, inputs and versions.
- `scripts/`: `srch.py K N`, `inject_run.py K N NPER SEED`, `triage.py RUN_DIR`, `analyse.py RUN_DIR OUT [--record]`,
  `record_inject.py RUN_DIR OUT_JSON [--record]` (run from a work folder holding `sample.csv`).
