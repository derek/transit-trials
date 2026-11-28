# TTS-0066: More planted black holes for our own orbit refit (GB5)

Hourly run, 28 Nov 2026 (ledger: Gaia focus A6c). **A code check, not a search: no real star was searched and no
rule changed.** It repeats [TTS-0065](../TTS-0065/) with 16 new planted orbits, to narrow that run's wide range.
The frozen black hole plan and the GB5 code (`discovery-gaia-dr4/scripts/bh_gb5.py`) are used exactly as they are.

## Result in plain words

**The refit kept 14 of these 16 planted black-hole-like orbits; together with TTS-0065 it kept 23 of 28 (95% range
64-92%).** Every planted orbit with a true minimum mass of 10 Suns or more was kept (10 of 10 pooled, range 72-100%).
Orbits like the known black holes BH1 and BH2 (true minimum mass 5-10 Suns) were kept 8 of 11 times (43-90%).
All 5 pooled misses had a true minimum mass under 10 Suns, and 4 of the 5 failed only the "drop one year" check.

So GB5 is reliable for heavy dark companions and loses roughly one in four of the lighter ones near the 3-Sun line.
That is the cautious design working as intended (it would rather miss a borderline case than keep a false one), but
it means a DR4 "no" from GB5 on a 4-9 Sun orbit is weak evidence, not a ruling. This test planted only orbits, so it
says nothing about false alarms (TTS-0064's self-test and the plan's release-day control cover that).

| Condition (pooled, 28 orbits) | Held | 95% range |
|---|---|---|
| Same period (within 3 sigma) | 28/28 | 88-100% |
| Beats all 200 shuffled copies | 28/28 | 88-100% |
| Cautious dark mass above 3 Suns | 27/28 | 82-99% |
| Still above 3 Suns with any one year dropped | 23/28 | 64-92% |
| **All four (GB5 pass)** | **23/28** | **64-92%** |
| GB5 pass, true minimum mass 10 Suns or more | 10/10 | 72-100% |
| GB5 pass, 5-10 Suns (BH1/BH2-like) | 8/11 | 43-90% |
| GB5 pass, under 5 Suns | 5/7 | 36-92% |

This run alone: 14/16 (64-97%); both misses (true 3.8 and 6.3 Suns) failed only the dropped-year check. Pooled,
the cautious mass came out at a median 0.89 of the true value and the worst dropped-year value at 0.79.
Source: `numbers.json` (keys `this_run` and `pooled`), recomputed from `data/planted.jsonl.gz` and
`../TTS-0065/data/planted.jsonl.gz`.

## How it was done
- Same script as TTS-0065 (`scripts/s01_plant.py`), with a new random seed (2026112866) and the 12 Gaia look-time
  stars TTS-0065 used left out, so the two runs are independent draws from the same mix and can be pooled.
- Each orbit sits on a different star's real Gaia look times from ESA's GOST forecast ([TTS-0062](../TTS-0062/), cut at
  DR4's end). Drawn at random: period 100-2000 d, true minimum mass 3-30 Suns, G 12-17, distance 0.5-2 kpc,
  eccentricity 0-0.6, random orientation. The per-look position error is an approximate stand-in, not a Gaia number.
- About 2 minutes per orbit on 4 cores (16 orbits in 30 min).

## Files
- `scripts/s01_plant.py` plants and refits; `scripts/s02_analyse.py` writes `numbers.json` and the verdict rows.
- `data/planted.jsonl.gz`: one line per orbit (truth, fit, each condition). `data/run.log`: progress log.
- Verdict rows: run `2026-11-28_gaia-dr4-bh-gb5-planted_d09204` (16 rows, test `bh.GB5`, data_kind injected; the star id
  is only the source of the look times, the data are fake).
- Left for later: ~12 more orbits would bring the pooled set to the ~40 aimed for; fainter stars (G 17-19) untested.
