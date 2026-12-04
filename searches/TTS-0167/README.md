# TTS-0167: Ember's false-positive score on all of its data at once

**Result: Ember stays Vetted.** Scored on every TESS sector together (31 sectors, 2018-2023, one 30-minute light
curve), TRICERATOPS gives a 11.4% chance that the dip is not a planet on a Gaussian-process-cleaned light curve
(5 runs, range 10.4 to 12.0%) and 54% on the toolkit's own cleaning (5 runs, 51 to 58%). Both are far above the
1.5% line for a Strong candidate. The two numbers disagree with each other by a wide margin and I could not explain
why in this run, so treat the score as unstable rather than as a measurement. Both assume the dip is real and a
typical target. Under "when in doubt, downgrade" ([DECISIONS.md](../../docs/DECISIONS.md)) nothing here supports
Strong.

Ember is TIC 38699429, case [TTC-0007](../../cases/TTC-0007/). Run on 4 Dec 2026 by an AI helper
(claude-sonnet-5-5) at the project lead's request, following [TTS-0164](../TTS-0164/README.md), which showed the
score swinging from about 1% (2020-21 data) to 10-21% (2023 data).

## What was done

TRICERATOPS takes one exposure length. To give it all the data, every sector's NASA TESS-SPOC full-frame points
were averaged into 30-minute bins (the longest exposure in the data, from 2018-19) and the calculator was told the
exposure is 1,800 s. Two cleanings, each with the period, timing and depth from TTS-0164's fit of the same cleaning:

| Input | Points within 3 dip-lengths of transit | FPP (mean, range of 5 runs) | Nearby-star part (NFPP) |
|---|---|---|---|
| Gaussian-process cleaning, all sectors, 30-min bins | 1,022 | 11.4% (10.4-12.0%) | 8.2% (7.7-9.0%) |
| DIPLO 0.5.0 cleaning, all sectors, re-binned to 30 min | 1,034 | 53.8% (50.9-57.8%) | 41.0% (38.4-45.0%) |
| *TTS-0164: 2020-21 data only, GP cleaning, 15-min bins* | *723* | *0.62%* | *0.22%* |
| *TTS-0164: 2023 data only, GP cleaning, 15-min bins* | *554* | *10.0%* | *5.3%* |

Stellar mass and radius came from the TIC through the toolkit. Gaia's nearby-star list came from ESA's archive;
the Heidelberg copy answered with an error page (HTTP 400). The first attempt (file
`FAILED_no_gaia_field_stars_gp_chunk0.json`) used a one-copy shim that failed, so TRICERATOPS skipped its
background-star scenarios; the toolkit marked it *unmeasured* and it is not used. Only 5 runs per input (about 16
minutes each) were made, not 20: the margin to the 1.5% line is a factor of seven or more, so more runs would not
change the tier.

## Caveats

- **Not explained: why the DIPLO input scores 54% and the GP input 11%.** In TTS-0164 the two cleanings agreed
  on the same 2020-21 data. Possible causes are my re-binning of DIPLO's 15-minute bins to 30 minutes or DIPLO's
  transit-masked cleaning acting differently on the 30-minute 2018-19 sectors; I did not test either.
- 30-minute averaging smears a 1.4-hour dip, and TRICERATOPS is told so, but this is a less sharp input than the
  2020-21 slice. So all-data scoring is not a better measurement, only a different one.
- Five runs per input; no independent second pipeline (QLP does not cover this star).

## Suggested test improvements

- Score each exposure length and each season separately and report the spread (as TTS-0164 suggested); a single
  all-data input is harder to interpret because averaging to the coarsest cadence throws away sharpness.
- Find out why cleaning matters so much once 2018-19 data are included.

Scripts: [`scripts/all_sectors.py`](scripts/all_sectors.py). Raw output: `data/tri_all_*_chunk0.json`.
