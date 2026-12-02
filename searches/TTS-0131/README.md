# TTS-0131: one odd dip on the red dwarf TIC 233683153 (single-dip check)

**Result: ruled out as a glitch.** The "dip" is not a passing object. It sits in the first five hours of TESS
sector 78 (April 2024), right after a stretch the TESS team flagged for scattered light. In those hours the star's
measured brightness slides down from 14% too bright, the sky background is still falling, and the star's image is
still drifting across the camera (by 0.3 pixels over a day). The brightness overshoots below normal and recovers:
that is the shape of the camera settling, not of something crossing the star. It fails 5 of the frozen single-dip
tests. No candidate, nothing claimed.

Claimed from the hourly ledger line added by TTS-0128 (1 Dec 2026). Run 1 Dec 2026, about 21:50-22:15 UTC,
DIPLO 0.2.0 (the pinned toolkit), model claude-opus-5-5.

![The start of sector 78](figures/sector78_start.png)

## A correction to TTS-0128

TTS-0128 wrote that the dip was "at BTJD 1776.94" (October 2019). That number is the *reference time* the
periodic search printed for its 150.7-day signal, not when the dip happened: at 1776.94 TESS was in its
mid-sector break and has no data at all. All three long-period signals TTS-0128 saw on this star (150.70 d,
217.18 d and 398.39 d, `TTS-0128/data/search.jsonl.gz`) land on the same single moment, BTJD 3434.6, in the only
place the light curve has data at those phases. A note pointing here was added to the TTS-0128 write-up.

## What was done (cheapest first)

1. **Single-dip search** (`scripts/s01_star.py`, toolkit `transit.single`, 2-15 hour boxes) over all 40 TESS-SPOC
   sectors of the star, on the real light curve (dips) and on the same light curve flipped upside down (bumps,
   the noise check), with identical steps. Events stronger than SES 7: 17 real, 8 upside-down
   (`data/star.json`). The strongest real event at the TTS-0128 dip is t = 3434.61 (SES 13.4, 2-hour box).
2. **Frozen single-dip tests** `calibration/single_transit_gates_v4.yaml` on all 25 events, real and upside-down
   alike (`scripts/s02_gates.py` -> `data/gated.json`). The SES cutoff comes from `sgates.ses_cutoffs` for a
   16-star search (the TTS-0128 slice the dip came from) and this star's own upside-down run: 15.0 for dips
   under 6 hours, 10.0 for longer ones. **Every one of the 25 events fails at least one test** (no real event and
   no upside-down event passes), so the two expensive steps were not run and stay *not measured*: the
   other-stars-dipping-at-once check (C1) and the known-asteroid look-up (A1).
3. **The dip itself, t = 3434.61** (`data/gated.json`):

   | Test | Measured | Needs | Result |
   |---|---|---|---|
   | Distance from the start/end of data (C3) | 0.21 d | at least 0.5 d | fail |
   | Star image moves during the dip (C6) | 12.6 sigma | under 5 | fail |
   | No bump within a day (C8) | 1 bump | none | fail |
   | Star otherwise quiet (C10) | 5.12 | under 5.0 | fail |
   | Signal strength (SES) | 13.4 | above 15.0 | fail |
   | Not near a NASA signal time, star not a TOI, quality flags, background, symmetry, depth, size, duration | | | pass |

   The fitted depth there is 1.4% (a box fit gives 3.5% at its deepest 2 hours), which on a 0.38-Sun star would be
   an object about 5 Earth radii across if it were real.
4. **Pixel and data-quality look** (`scripts/s04_figure.py`): the sector starts at BTJD 3434.27; the first 3.4
   hours carry TESS quality flags (mostly scattered light, bit 4096) and are dropped; the brightness of the first good
   hour is 1.137, falling to 0.975 at the "dip" and recovering by 3434.9. The background is still falling and
   the star's row position still drifting for another day. The same overshoot pattern is what TESS's thermal
   and scattered-light settling at the start of an orbit looks like.

Results are in the shared verdicts table (runs `2026-12-01_single-dip-check-tic233683153_*`, one row per event
and test, real and upside-down, plus a final verdict row).

## Notes

- NASA's lists for this star (`data/star.json`, `known`): no TOI; two SPOC TCEs at 250.157 d and 1,424.56 d with
  epochs 1734.81 and 1916.84, neither near 3434.6, and both placed 28-39" off the star by NASA's own centroid test.
- The shared table's `vd.explain(233683153)` answered "never tested" although TTS-0128 had written rows for this
  star; its rows were found by reading the run files directly. Logged as a ledger finding (tooling, not a test).

## Suggested test improvements

None. The periodic search let a single start-of-sector glitch reach the queue as three long-period signals, but
its "at least two dips" check (G2_ntr) already rejected all three, and the single-dip tests reject the event; no
fake planets or upside-down signals were measured here to show a cost.
