# TTS-0296: Q-0114, do Gaia's own speed readings show that its transit candidates are stars?

**Result: 37 of the 876 stars we could measure are shown to have a companion of more than 80 Jupiter masses (a star), 4.2% (95% range 3.1-5.8%).**
Another 49 have a companion above 13 Jupiter masses (the brown dwarf range). For 790 stars the speeds cannot rule a planet out, and that is not
a pass: it only means Gaia's readings are too coarse. 131 of the 1,007 stars are **not measured** (44 have no valid speed, 87 have fewer than 10).
Prediction (written first): "a fifth to a half called star". **Missed**: the share is 4.2%, far under a fifth. Most of Gaia's candidates are
simply beyond what Gaia's own speed readings can test. Nothing here makes a candidate a planet; no verdict changes for any of our cases.

## Idea and prediction (written before the run)
Gaia DR4 lists 1,007 stars whose light dips like a transit. If the dip is a star in front, the star's speed toward and away from us swings by tens of
km/s; a planet swings it by metres per second. Gaia measured speeds for many of them. Prediction: a fifth to a half of the stars with at least 10 speeds
come out as STAR; under 10 speeds is not measured. The full rule, including the controls, is `data/RULE_WRITTEN_FIRST.md`, written before any fit.

## What was done
- `scripts/s01_bulk_all.py`: Gaia DR4 `Spectroscopy/RvsEpochParametersSingle`, read from ESA's bulk files (cdn.gea.esac.esa.int) with HTTP range reads
  (868 files, about 95 GB read, about 10 minutes; all 1,007 stars had rows). Kept rows with `rv_validity_flag` true and `outlier_status` 0: 43,557 rows read, `data/rv_all.parquet`.
- `scripts/s02_fit.py`: per star, a circular-orbit sine fit at Gaia's own period (and at the TESS period where TTS-0225/0226 found one: only 9 stars) with an extra-scatter term;
  swing K; companion mass from the lower 95% bound on K (edge-on, so a minimum), with the primary's mass from Gaia DR3 FLAME (ESA TAP copy; the Heidelberg copy returned an error;
  771 of 1,002 stars have one, the rest use 1.0 Sun and are flagged). Output `data/rv_fits.csv`, `data/rv_summary.json`. 200 scrambled copies per star and period.
- `scripts/s03_record.py`: 1,007 rows in the verdicts table (test `gaia.dr4_rv_swing`, run `2026-12-09_q0114-gaia-rv-swing_73e91c`). STAR and BROWN DWARF RANGE are `fail`, the rest `info`
  (never `pass`), under 10 speeds `unmeasured`. No DIPLO gate or light-curve search was used; the installed release was 0.17.2 (`pypi-latest`, commit a58856ff).

## Numbers (`data/rv_summary.json`, `data/rv_fits.csv`)
| Verdict (rule written first) | Stars |
|---|---|
| STAR: companion lower bound above 80 Jupiter masses | 37 (4.2% of 876; 95% 3.1-5.8%) |
| BROWN DWARF RANGE: above 13 | 49 |
| NOT RULED OUT: speeds cannot exclude a planet | 790 |
| NOT MEASURED: under 10 valid speeds | 131 (44 none, 87 with 1-9) |

Controls:
- **Scrambled speeds:** 1,043 of 175,200 scrambled fits (0.60%, 95% 0.56-0.63%) would be called STAR, under the 1% the rule allowed, so the STAR calls are usable. But it is not nothing: about 5 of the 37
  could be chance. The chance calls sit on a few stars: 11 of the 37 STAR stars were also called STAR by 3 or more of their own 200 scrambled copies, and a few by over half
  (`data/star_calls_all.csv`, column `scr_star`). A stricter reading, decided after seeing this, is 26 STAR stars with at most 2 of 200 scrambled copies calling STAR (`data/star_calls_strict.csv`).
  That stricter list is a way of reading the table, not a new rule.
- **Confirmed planets on Gaia's list:** 218 are on the list (NASA pscomppars, matched by Gaia DR3 id, mass under 13 Jupiter masses), 200 measured. **None was called STAR (0 of 200, under 3/200).**
  199 came out NOT RULED OUT and one, Kepler-12 (0.43 Jupiter masses, 4.44 days; Gaia's period is 9.19 days), came out BROWN DWARF RANGE (lower bound 14.7 Jupiter masses, with 14 of its 200 scrambled copies doing the same), a chance call at a wrong Gaia period.
  The rule says they must not be called STAR, and they are not.

## Limits
- Gaia's period may be a false rhythm (TTS-0224). The TESS period was tried for only 9 stars (6 measured), so a real swing at another period would be missed for the rest: NOT RULED OUT is not "a planet".
- Edge-on orbits give minimum masses. The 20% mass error of TTS-0230 is not in the lower bound; the primary's mass is assumed 1.0 Sun for 7 of the 37 STAR stars.
- Gaia speeds are coarse for faint and hot stars, so a NOT RULED OUT planet-sized dip is usually just untestable.

## Hunch
Hunch: none this run.

## Suggested test improvements
None. (No search or vetting test was involved; the speed check is a measurement only. Whether a Gaia-speed gate should join DIPLO is the coordinator's call, not a finding from this run.)
