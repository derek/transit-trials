# TTS-0225: Do Gaia's dip lists fail TESS more often when Gaia caught only 3 dips? (hunch H-0224)

**Result: yes, hunch H-0224 held up.** Gaia's list of possible transits was checked against TESS for 153 clean stars (TTS-0192
to TTS-0208). For 40 of the 116 stars that showed **no** dip in TESS at Gaia's rhythm (34%, 95% range 26-44%), Gaia's rhythm
rests on only 3 separate dips. Among the 37 stars that **did** dip in TESS, only 2 do (5%, 95% range 1.5-18%). That is 6.4 times
more often, and the two ranges do not overlap. The gap holds within each brightness range and each Gaia-period range we checked,
so it is not just faint stars or long periods. This fits the idea that a rhythm built from only 3 dips is often a false one, as
with TIC 99146025 (TTS-0224). It does not prove it: 3 low snapshots can also be noise. The test that would settle it is
queued (below).

## The idea in plain words
Gaia takes about 100 short snapshots of each star over five and a half years. To list a star as dipping, it needs several of
those snapshots to catch it dimmed and to line up on one rhythm. With only 3 dips, many different rhythms fit equally well, so
Gaia may pick the wrong one. If that happens often, the stars that "failed" our TESS check (we only looked at Gaia's rhythm)
should more often be the ones where Gaia had just 3 dips.

## Rule written before the count (not changed afterwards)
`data/RULE_WRITTEN_FIRST.md`, copied from the hunch file: count separate Gaia dips per star (snapshots within half of Gaia's dip
length of Gaia's own dip times, more than 1 day apart = separate). HELD UP IF the share with 3 or fewer dips is at least 1.5 times
higher among stars with no TESS dip at Gaia's rhythm than among stars with one, and the two 95% (Wilson) ranges do not overlap.

## What was done (`scripts/`, `data/`)
1. `s01_fetch_all.py`: Gaia DR4 G snapshots for all 153 stars from ESA's bulk files (`Photometry/EpochPhotometry`, 141 regions,
   partial downloads, 152 seconds; ESA's DataLink service answered 503 earlier tonight, TTS-0224). All 153 found: 53 to 189
   snapshots each, median 92. Gaia's dip table rows (`vari_planetary_transit`) from the Heidelberg (ARI) copy of the archive.
   Stars and their TESS result: `ops/astrobot/dr4_scout/gaia_vs_tess/stars.csv` (column `dips_at_gaia_period`).
2. `s02_count.py`: dips per star (`data/dip_counts.csv`) and the test (`data/h0224_result.json`).
3. Not deciding, to look for other causes: `s03_strata.py` (by brightness and TESS light-curve source, `data/strata.json`) and
   `s04_period.py` (by Gaia's period, `data/period_strata.json`).

## Hunch follow-up
**H-0224** (raised by TTS-0224): "Gaia DR4 transit candidates whose rhythm rests on 3 or fewer separate dips often carry a false
rhythm". **Verdict: held up** (`data/h0224_result.json`).

| | Stars | With 3 or fewer Gaia dips | Share (95% range) |
| --- | --- | --- | --- |
| No TESS dip at Gaia's rhythm | 116 | 40 | 34% (26-44%) |
| TESS dip at Gaia's rhythm | 37 | 2 | 5% (1.5-18%) |

- Ratio 6.4 (rule: at least 1.5); ranges do not overlap. No star unmeasured. Every star has at least 3 dips; median 4 dips for the stars with no TESS dip, 5 for those with one.
- **Not brightness:** within each brightness range the share is higher for stars with no TESS dip, e.g. G 12.5-13.0: 9 of 26
  against 1 of 6; fainter than G 14: 12 of 29 against 0 of 22 (`data/strata.json`).
- **Not period:** stars with 3 dips do have longer Gaia periods (median 4.4 against 2.1 days), and a longer period gives TESS
  fewer dips to see. But within period ranges the gap stays: 2-4 days, 7 of 32 against 0 of 22; 4-8 days, 13 of 18 against 1 of
  5 (`data/period_strata.json`). The groups are small, so this is a check, not proof.
- **What it does not show:** whether those 40 stars really dip at another rhythm. Three low snapshots can also be chance
  (noise or a passing glitch), which would give the same pattern. Telling the two apart needs a TESS search of the 40 stars with
  no rhythm assumed, then the TTS-0224 check of whether Gaia's dips land on any TESS rhythm found (queued, see below).
- Side note: Gaia's own `num_in_transit` column never matched our count of snapshots in the dip (0 of 153) and is never 3 or
  less, so it seems to count something else (perhaps detector readings); we used the snapshots.

## Hunch
Hunch: none this run beyond the queued test. (The obvious next question, "do the 40 stars dip at another rhythm?", is a queue
file, not a new hunch.)

## Suggested test improvements
none.

## Sources and files
Gaia DR4 snapshots: ESA bulk Parquet files (cdn.gea.esac.esa.int); `vari_planetary_transit`: Heidelberg (ARI) TAP; TESS results:
`ops/astrobot/dr4_scout/gaia_vs_tess/stars.csv` (TTS-0192 to TTS-0208, not re-run). The 40 stars for the follow-up:
`data/few_dip_non_dippers.csv`. No verdicts rows (a count across stars; no star was tested). No upside-down copy or planted fakes:
this compares two groups of an existing result, and its chance level is the 95% ranges. Written by hand (no Platform spend).
