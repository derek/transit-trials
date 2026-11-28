# Filling in missing tests on existing cases (2026-11-26)

**In plain words:** the website's table of every case against every test had many blank cells.
Some were blank because the test makes no sense for that kind of case (star-pair tests on a planet
candidate, for example). Others were tests that apply but had never been run, mostly because the
two Gaia tests were invented after most cases were written up. This run did two things:

1. Ran four existing, frozen tests wherever they were missing: the two new Gaia tests (an
   eclipsing binary next door? does the star's speed jump around?), "not starspots" (rotation)
   and "every season". No check, cutoff or search code was changed.
2. Changed the table so a blank cell now has one meaning only: "applies, not run yet". Tests
   that don't apply show **n/a**; tests not needed because the case was already ruled out show a dash.

## Results (source: `data/results.json`)

No verdict changed. Every case that survived or was a lead before is unchanged.

| Case | Gaia EB next door | Gaia velocity scatter | Not starspots | Every season |
| --- | --- | --- | --- | --- |
| TOI-7900.01 (TIC 177037840) | pass | pass (3.4 km/s) | pass | pass |
| TOI-7552.01 (TIC 235057120) | pass | pass (2.2 km/s) | pass | pass |
| TOI-7879.01 (TIC 237926599) | pass | not measured (too faint) | pass | pass |
| TOI-7737.01 (TIC 238334463) | pass | not measured (too faint) | not measured (QLP only) | not measured (QLP only) |
| TOI-7673.01 (TIC 25154148) | pass | pass (2.3 km/s) | not measured (QLP only) | not measured (QLP only) |
| TOI-7871.01 (TIC 279475441) | pass | pass (6.2 km/s; cutoff 8.4) | pass | pass |
| TOI-7766.01 (TIC 384482338) | pass | not measured (too faint) | not measured (QLP only) | not measured (QLP only) |
| TOI-7930.02 (TIC 4206066) | pass | pass (1.0 km/s) | pass | pass |
| TIC 402710280.01 | pass | pass (0.7 km/s) | pass | pass |
| TIC 38699429.01 | already shown | already shown | already shown | already shown |
| TIC 193980106 (single dip) | n/a (needs a period) | pass (0.2 km/s) | n/a | n/a |
| Ruled out: TOI-7555.01 (TIC 307036187) | pass | not measured | pass | pass |
| Ruled out: TOI-7761.01 (TIC 45636452) | pass | **fail (17.2 km/s)** | not measured (QLP only) | not measured (QLP only) |
| Ruled out: TIC 278139343 | pass | not measured | pass | pass |

- TOI-7761.01 was already ruled out (a companion star); Gaia's velocity scatter independently agrees.
- TOI-7871.01's 6.2 km/s scatter passes but is the closest to the cutoff; it fits the existing
  "is the star single?" caveat on that case.
- "QLP only": these stars have only the MIT Quick-Look light curves, and the shared toolkit reads
  NASA SPOC light curves only, so rotation and seasons are recorded as *not measured*, never as passed.
  Teaching the toolkit QLP is a code change, held until the regression gate merges.
- "Too faint": Gaia publishes a speed scatter only for stars brighter than about G_RVS 12.

## Still not run (blank cells on the site, 96 of them)
Mostly the deeper, slower tests on the NASA candidates re-vetted on 2026-11-26: the upside-down
null for those signals, the shape test, old photographs, asteroid check, egg-shape test, and
independent evidence; plus star-size and re-timing checks on some eclipsing-binary and triple cases.
These are the next batch.

## How to rerun
```bash
cd tools && python3 ../searches/TTS-0011/case-backfill-2026-11-26/scripts/run.py      # writes data/results.json
python3 ../searches/TTS-0011/case-backfill-2026-11-26/scripts/write_verdicts.py       # shared verdicts table
python3 ../searches/TTS-0011/case-backfill-2026-11-26/scripts/to_cases.py             # case.yaml test lines
```
Cutoffs: `calibration/vetting_gates_v1.yaml`, `calibration/periodic_gates_v4.yaml`. TOI ephemerides
from the ExoFOP TOI list fetched 2026-11-26T02:34Z (`fetched` in results.json). Verdicts run
`2026-11-26_case-backfill-2026-11-26_449d4c`.
