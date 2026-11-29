# TTS-0065: How often does our own orbit refit (GB5) catch a planted black hole?

Hourly run, 28 Nov 2026 (ledger: Gaia focus A6b). **A code check, not a search: no real star was searched and no
rule changed.** The frozen black hole plan (`docs/gaia_dr4_black_holes/prereg_bh_v1.yaml`) and the GB5 code
(`discovery-gaia-dr4/scripts/bh_gb5.py`, self-tested in [TTS-0064](../TTS-0064/)) are used exactly as they are.

## Result in plain words

**The refit kept 9 of 12 planted black-hole-like orbits (95% range 47-91%).** All 3 misses had a true dark mass
close to the 3-Sun line (true minimum masses 3.3, 5.1 and 9.1 Suns), where the cautious lower bound the gate uses can
dip below 3 Suns. Every planted orbit with a true minimum mass of 10 Suns or more was kept (3 of 3, range 44-100%).
Twelve trials is a small number, so the range is wide; it is an early reading, not a settled rate.

What GB5 asks (all four must hold): we find the same period as Gaia's team, the cautious (2-sigma low) dark
mass is still above 3 Suns, the orbit beats 200 copies with the measurement times shuffled, and it survives dropping
each calendar year in turn.

| Condition on its own | Held | 95% range |
|---|---|---|
| Same period (within 3 sigma) | 12/12 | 76-100% |
| Beats all 200 shuffled copies | 12/12 | 76-100% |
| Cautious dark mass above 3 Suns | 11/12 | 65-99% |
| Still above 3 Suns with any one year dropped | 9/12 | 47-91% |
| **All four (GB5 pass)** | **9/12** | **47-91%** |

First condition missed: dropping a year 2, the cautious mass 1. The cautious mass came out at a median 0.85 of the
true value, and the worst dropped-year value at a median 0.76 of it, so orbits within a factor of about 1.5-3 of
the 3-Sun line are at risk of being missed (one miss had a true minimum mass of 9.1 Suns). The three known black
holes have minimum masses of roughly 7 (BH2), 8 (BH1) and 30 (BH3) Suns from their published masses, so BH1 and BH2
sit in the zone where misses happened. This test planted only orbits, so it says nothing about false alarms;
those were checked in TTS-0064's self-test and are the plan's 300-orbit release-day control.

## How it was done
- 12 orbits (the hour allowed 12 of a planned 20; about 2.4 min each on 4 cores), each on a different star's real
  Gaia look times from ESA's GOST forecast ([TTS-0062](../TTS-0062/), cut at DR4's end, 2020-01-28).
- Drawn at random (seed 2026112865): period 100-2000 d, true minimum mass 3-30 Suns, brightness G 12-17,
  distance 0.5-2 kpc, eccentricity 0-0.6, random orientation.
- Per-look position error: an **approximate stand-in** (0.06 mas at G 13 and brighter, 0.15 at G 15, 0.38 at G 17),
  not an official Gaia number. Scan angles and parallax factors are synthetic, as in TTS-0064's self-test.
- Gaia team's period stand-in = the true period with an error of 0.5 d or 0.5%, whichever is larger.

## Files
- `scripts/s01_plant.py` plants and refits; `scripts/s02_analyse.py` writes `numbers.json` and the verdict rows.
- `data/planted.jsonl.gz`: one line per orbit (truth, fit, each condition). `data/run.log`: progress log.
- Verdict rows: run `2026-11-28_gaia-dr4-bh-gb5-planted_604400` (12 rows, test `bh.GB5`, data_kind injected; the
  star id is only the source of the look times, the data are fake).
- Left for later (ledger): more planted orbits for a tighter range (aim ~40), and the same on fainter stars.
