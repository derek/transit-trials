# Do Gaia's brown-dwarf and giant-planet companions pass in front of their stars? Part 2: the stars without NASA light curves, timed with Gaia DR4 (clean negative)

**In plain words:** No transit was found. Gaia measures tiny wobbles in stars caused by an unseen companion; from the
wobble we get the companion's mass, mostly brown dwarfs ("failed stars", 13-80 Jupiter masses) and some giant planets.
In November ([TTS-0042](../TTS-0042/)) we looked for such companions passing in front of 512 stars in NASA's TESS-SPOC
light curves. 271 stars had no TESS-SPOC light curve and were left *not measured*. This search covers those 271 stars,
using MIT's Quick-Look Pipeline (QLP) light curves instead, and Gaia's new fourth data release (DR4, 2 December 2026)
to work out when each companion would have to cross its star. **No dip passed the tests and beat the upside-down bar.**
That was the expected answer: even if every check were perfect, we expected to catch about 0.2 transits in this
sample, because the orbits are long (hundreds of days) and a transit needs the orbit lined up within about half a
degree of edge-on.

Run 2 December 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search (ledger line Gaia B9, slice 1).

## What was searched

| | |
|---|---|
| Sample | The 271 stars of TTS-0042 with `measured=False` in `searches/TTS-0042/data/coverage.csv`: Gaia DR3 hosts of companions under 80 Jupiter masses that have no TESS-SPOC light curve (mostly fainter stars) |
| Gaia DR4 orbits | DR4 `nss_two_body_orbit`, read in full from ESA's bulk Parquet files (1,788 files, 2.6 GB, 33 s; Gaia's query service was still refusing on release day). Matched by source id (256 stars) or by position within 1.5" after moving DR4's 2017.5 position back with its proper motion (1 star); **14 stars have no DR4 orbit**. 183 stars have two DR4 solutions (an `Orbital` one plus an `OrbitalAlternative`); both were used for the timing windows (`data/sample_all_solutions.csv`) |
| Predicted transit times | From each DR4 orbit (period, time of closest approach, eccentricity, orientation; Gaia times are JD - 2455197.5 per the file header): the two moments the companion is lined up with the star along our line of sight, between July 2018 and early 2026. Astrometry alone can't say which of the two puts the companion in front, so both were kept. The uncertainty of each time comes from 300 draws within DR4's errors (`data/windows.csv`, 6,273 windows on 257 stars). These windows turned out wide: median ±100 days (3 sigma) |
| Light curves | MIT QLP full-frame light curves through the shared cache (`lccache` source `qlp`). **241 stars measured** (1,359 sectors); 28 have no QLP light curve and 2 have no usable sector: **30 not measured** |
| Method | Toolkit (DIPLO 0.4.0, pinned) single-dip search on each whole light curve, real and upside-down (flux flipped), then the frozen single-dip data-quality gates of `calibration/single_transit_gates_v4.yaml` (C0, C2-C10, as [TTS-0153](../TTS-0153/)) on both, and the strength cutoff from the upside-down run (`sgates.ses_cutoffs`: the larger of the upside-down maximum and the v4 floor). Then: does a dip fall inside a predicted window? The same window rule was applied to the upside-down dips. No cutoff or test was changed |
| Verdicts table | Rows `search.screened` and `search.ses` per star, real (run `2026-12-02_gaia-dr4-lowmass-companions-qlp-s1_3cd46a`) and upside-down (`..._1d1c45`); the 30 stars without light curves are `unmeasured`. These stars' only earlier rows were TTS-0042's `unmeasured` ones |

## What happened (numbers from `numbers.json`)

1. **Dips found:** 1,257 real and 1,266 upside-down dips with strength above 5. Most sit at the edge of a data gap
   (1,033 of the real ones fail the gap-edge test C2, as expected for QLP's sector edges). **39 real and 50
   upside-down dips pass every quality gate.**
2. **The bar from the upside-down run:** 24.5 for dips under 6 hours (the frozen v4 floor) and 16.30 for 6 hours and
   longer (the strongest upside-down dip that passed every gate, TIC 467215109). **No real dip beats it.** The
   strongest real dip that passed the gates, TIC 165552086 (two 2-hour, ~6.7% dips 14 days apart, strength 17.96,
   inside a predicted window), is below the 24.5 bar for short dips. Two dips 14 days apart can't both be a companion on a
   330-day orbit; they look like a neighbouring eclipsing star or an instrument effect, not a transit.
3. **Inside the predicted windows:** 29 real and 39 upside-down gated dips fall inside a window: about the same number,
   which is what chance gives with windows this wide.

## How much could this search see?

- **Gaia DR4's timing is loose for these stars:** half of the predicted windows are wider than ±100 days, because
  the time of closest approach and the orientation are poorly pinned for nearly round orbits. 136 windows on 42
  stars are narrower than a quarter orbit and have data at their centre; 80 stars have QLP data at some predicted
  centre.
- **Fake companions** (`data/inject.jsonl`, `scripts/s03_inject.py`): one Jupiter-size and one Saturn-size dip planted per
  measured star at a random time with good data, depth and length from TTS-0042's estimate for that star (median
  3.4% and 2.4%). Found and passed every gate and the bar: **Jupiter-size 116 of 241 (42-54%)**, **Saturn-size 78 of
  241 (27-39%)**. The losses are mostly dips near data gaps or sector edges (C2: 46 and 45), and quiet-star and
  shape gates (C4, C5, C7); 9 and 16 were not found at all. The same pattern as TTS-0042's fakes.
- **Expected yield** (`scripts/s06_expect.py`): for each star, the chance its companion transits given DR4's tilt and its
  error, times the chance one crossing falls in the QLP data: **0.21 transits expected in the data** (0.21 with random
  tilts too: DR4's tilt errors of 1-3 degrees are still much larger than the half degree a transit needs). With
  about half of real dips kept by the gates, about 0.1 detections were expected. The best single chance was
  TIC 377073955 (DR4 tilt 90.6 ± 2.4 degrees, 75% of the orbit covered; 12%): its predicted windows have data at the
  centre and show no dip that passes the gates.

## What a negative here means (and doesn't)

No transit of a Gaia low-mass companion is visible in the QLP light curves of 241 of these 271 stars. It says little
about any one star: most orbits were only partly watched, the windows are wide, and 30 stars were not measured. With
TTS-0042, 753 of the 783 Gaia DR3 companion hosts have now been searched in TESS data. DR4 has many more companion
orbits than DR3 (its own `nss_two_body_orbit` list, not just the DR3 sample); a search of DR4's new companions is a
separate job.

## Not done in this slice (queued)

- The 30 stars with no QLP light curve: TESScut (cut light curves straight from the TESS images).
- Dips in the narrow windows were not looked at by eye one by one; none passed the gates and the bar.

## Notes for later runs

- **QLP renamed its flux column.** Newer QLP files (later sectors) have `DET_FLUX` instead of `KSPSAP_FLUX`, and a
  star's combined light curve then has `KSPSAP_FLUX` empty in those sectors. TTS-0019's QLP adapter reads only
  `KSPSAP_FLUX`, so it silently drops the newer sectors (36 of the first 40 stars here lost sectors; the first try of this run lost
  them, `scripts/s02_search.py` now takes whichever of the two is filled for each point). Any earlier search that used
  that adapter searched less data than it reported.

## Suggested test improvements

None. (The QLP column note above is a data-loading problem in a search-folder script, not a test; it is logged in
the ledger findings so earlier QLP searches can be checked.)

## Files

- `data/sample_all_solutions.csv`: the 271 stars, their DR3 numbers and every DR4 solution matched.
- `data/windows.csv`: every predicted crossing time with its spread.
- `data/search.jsonl.gz`: per-star search output (real and upside-down dips, window coverage, 30-minute scatter).
- `data/events.csv`: every dip with its gate results and window flag; `data/inject.jsonl`: the fakes.
- `numbers.json`: every number quoted above. `provenance.json`: versions, input hashes, model id.
- `scripts/`: `s01_match.py` (DR4 match + windows; needs the bulk files in a local folder), `s02_search.py`,
  `s03_inject.py`, `s04_analyse.py`, `s05_verdicts.py`, `s06_expect.py`. Each takes the output folder as its argument.
