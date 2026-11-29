# TTS-0080: checking a known quadruple star (TIC 454140642)

**Result: the published orbits pass a hold-out test.** Started from Kostov et al. (2021)'s orbits and run forward with
gravity, they predict the 9 clean eclipses TESS recorded from November 2025 to January 2026, almost five years after the
paper's last data, to 4.3 minutes (rms). A fixed schedule misses the same eclipses by 129 minutes.

Run 29 Nov 2026 by Claude (model `claude-opus-5-5`) for the project, to make a case page for one well-studied system of
two eclipsing pairs. Case page: [cases/TTC-0035](../../cases/TTC-0035/REPORT.md) (Quartet). Not a search for new
systems, and nothing here is a new find: the system is Kostov et al.'s.

## In plain words

TIC 454140642 is four stars in two pairs. Each pair eclipses (pair A every 13.6 days, pair B every 10.4 days) and the
two pairs circle each other every 432 days. Because the pairs pull on each other, their eclipses do not keep a fixed
schedule: in 2025 pair A's arrive about three hours early. A good model of the four stars should know that in advance.
We checked whether the published one does, using TESS data the paper never had.

## Method (rule written before the comparison was run)

All scripts and data are in the case folder, [`cases/TTC-0035/scripts/`](../../cases/TTC-0035/scripts/) and
[`data/`](../../cases/TTC-0035/data/).

1. `tess_eclipses.py`: every dip deeper than 3% in the TESS light curves (shared cache `lccache`: SPOC 2-minute data for
   sectors 32 and 98, SPOC full-frame data for sector 5), timed by fitting a smooth symmetric dip shape.
2. `nbody.py`: the four stars started on the paper's orbits (Table 6, osculating at BJD 2458437.5) and moved by Newtonian
   gravity (REBOUND, IAS15), with light-travel time; eclipse times listed 2008-2028. The four ways to read the paper's
   angle conventions were all tried, and the one that fits the paper's own eclipse times kept (`data/model_check.json`).
3. `compare.py`: as printed, the two pairs' starting periods drift from the paper's own 47 eclipse times by hours (526
   minutes rms), so the two starting periods (and phases) were fitted to those 47 times only (2008-2021): they moved by
   0.0029 and 0.0013 days, and the rms dropped to 6.3 minutes. Then the model predicted sector 98.
   Rule: pass if the sector 98 rms is under 3 times the rms on the 2018-2020 TESS eclipses AND under half the rms of a
   fixed schedule (the paper's mean periods). Eclipses blended with the other pair's, or with timing errors over 3
   minutes (cut by a data gap), are left out.
4. `centroid.py`: the SPOC 2-minute flux-weighted centroid in eclipse against out of eclipse, for each pair.
5. `make_quad_sim.py`: the data file for the case page's orbit player (a picture of the published model).

## Results

| | rms, minutes |
|---|---|
| Model as printed, on the paper's 47 eclipse times | 526.7 |
| Model with nudged starting periods, on the paper's 47 times | 6.3 |
| Model, our 15 clean TESS times 2018-2020 | 2.2 |
| **Model, our 9 clean TESS times Nov 2025 - Jan 2026 (hold-out)** | **4.3** |
| Fixed schedule, 2018-2020 | 24.6 |
| Fixed schedule, Nov 2025 - Jan 2026 | 129.2 |

Passes (4.3 < 3 x 2.2 = 6.5, and 4.3 < 0.5 x 129.2). Pair B's eclipses land within 2.6 minutes; pair A's arrive 4 to 7
minutes earlier than predicted, a small drift that grows from about 3.7 minutes in 2020. Centroid shift in eclipse:
0.002 ± 0.008 arcseconds (pair A, 8 eclipses), 0.014 ± 0.021 (pair B, 10).

Our 2018-2020 times agree with the paper's to within 1 minute for 12 of 15 eclipses; three of pair B's shallower
eclipses in December 2020 are 4-6 minutes later in our timing than in the paper's table. In 2025 the two eclipses of
pair A have swapped which is deeper (9.5% and 8.2%; in 2018 8.7% and 9.0%), as its oval orbit has turned by about 36
degrees since 2018 (the paper's apsidal period is 70 years).

Numbers: [`cases/TTC-0035/data/compare.json`](../../cases/TTC-0035/data/compare.json),
[`centroid.json`](../../cases/TTC-0035/data/centroid.json), [`tess_eclipses.csv`](../../cases/TTC-0035/data/tess_eclipses.csv).
Provenance: [`provenance.json`](provenance.json).

## Re-running

The light curves come from MAST through `lccache` (about 40 MB; not committed). `pip install rebound` (5.2.3 was used),
then run the scripts in the order above from the repository root. `compare.py` takes about 10 minutes.
