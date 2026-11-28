# Why TOI-7709.01 was missed, and the upside-down run for the fix (26 Nov 2026)

**In one line:** the more sensitive of the toolkit's two search scores was only run for long orbits; it now
runs for every period, TOI-7709.01 is found and passes every gate, and a fresh upside-down run of 500 stars
gives no false alarm.

TOI-7709.01 is a NASA planet candidate (TIC 399789568, 20.92-day period). It is a candidate, not a confirmed
planet. It is used here only as a known answer the search should be able to find.

## What went wrong

The search folds a star's light curve at many trial periods and scores each period two ways:

- **per season**: each observing season is folded on its own and the seasons' scores are added;
- **all data**: everything is folded together. This is more sensitive, because a real dip lines up across
  seasons and noise does not.

The all-data score was only computed for periods longer than a third of the star's *typical* (median) season,
on the idea that the per-season score handles shorter periods. TESS watched this star for one long season
(352 days) and two short ones (26 and 78 days). The typical season is 78 days, so the all-data score started
at 26 days and never tried 20.92 days.

The per-season score was left to find it and could not: each season adds its own best noise bump to the sum,
so the sum is noisy at every period, and the real dip gets no credit for lining up from one season to the next.

| At 20.92 days, same light curve | Score (SDE) | Cutoff |
| --- | --- | --- |
| Per-season score | 4.1 | 12.0 |
| All-data score, before (not computed below 26.1 days) | none | 14.86 |
| All-data score, after the fix | 16.5 | 14.86 |

The search keeps one peak per family of related periods, and here it keeps the half-period (10.46 days,
score 18.4). The vetting step then finds that only every second dip is there and folds it back to 20.92 days:
16 transits, 2,155 ppm deep, signal-to-noise 12.1, and it passes every quality gate.

Source: `data/toi7709.json`, written by `scripts/toi7709.py` on the final code.

## The fix

`tools/transit/periodic.py`: the all-data score covers the whole period range (`coherent_pmin`). Nothing else
changed, and no cutoff changed. The search takes about twice as long per star.
Test: `tests/test_toolkit_search.py::test_unequal_seasons_planet_is_found_by_the_all_data_score` (a copy of
this star's observing pattern with a weak planted planet; it failed before the fix).

## Does the wider search let noise through?

A wider search looks at more periods, so it could turn up more chance signals. The check is the standard one:
run the identical search on upside-down light curves, where any "dip" is noise by construction, and see whether
anything passes the gates.

- Sample: the same 500 red dwarfs as the toolkit's original calibration (`data/null500.csv`). All 500 were
  searched; none is unmeasured.
- 559 upside-down signals scored above 12 and were vetted (132 per-season, 427 all-data).
- **None passes the other gates**, in either score (`data/null_cutoffs.json`). The rule "cutoff = strongest
  upside-down signal that passes every other gate" therefore gives the floor of 12 for both.
- The cutoffs in `calibration/periodic_gates_v5.yaml` (12.0 and 14.86) are at or above that, so they stay.
  Lowering the all-data cutoff to 12 would be a loosening that nothing here needs, so it was not done.

One thing to know: 150 upside-down all-data signals on 67 stars are *stronger* than the 14.86 cutoff. They are
stopped by the other gates, not by the cutoff (first failed gate: wavy light between dips 47, odd/even mismatch
46, second eclipse 40, one event dominating 12, others 5). The closest calls fail only the flatness test
(TIC 260707853 at 2.603 d; TIC 233723616 at 4.529 and 5.353 d). So for short periods the protection against
false alarms now rests on the vetting gates, and a change that weakens those gates must repeat this run.

The run was done twice. The first pass used the code before three other toolkit fixes merged the same day
(starspot removal, a vetting detrend fix, a zero-scatter fix). The second pass, stored here, is on top of all
three: stars whose prepared light curve was unchanged kept their search result (324), the rest were searched
again (176), and every signal was vetted again with the current code (`scripts/run_null.py --reuse`).
Both passes gave zero passing signals.

## Effect on the scorecard (deep tier, real light curves)

| What it counts | Before | After |
| --- | --- | --- |
| Known TOIs among the search's top signals (of 24) | 16 | 22 |
| Known TOIs found and passing every gate | 12 | 14 |
| Upside-down light curves: signals passing every gate (100 stars) | 0 | 0 |
| Planted fake planets found (of 60) | 59 | 59 |
| Planted fake planets found and passing every gate | 41 | 42 |

Newly found: TOI-7709.01 and TOI-2267.03 (both pass every gate), TOI-2267.01, TOI-2267.02, TOI-5716.01 and
TOI-6714.01 (found, but each fails a gate or sits below the cutoff). Still missed: the weaker second planets
TOI-2441.02 and TOI-4572.02. Source: `tests/scorecard_baseline_run.json`.

## Files

- `scripts/run_null.py`: the upside-down search and vetting of every signal above 12; resumable; `--reuse`.
- `scripts/cutoffs.py`: the cutoff rule; writes `data/null_cutoffs.json`.
- `scripts/toi7709.py`: the before/after scores of TOI-7709.01; writes `data/toi7709.json`.
- `scripts/record_null.py`: writes the run to the shared verdicts table (sample `coherent-range-null-2026-11-26`).
- `data/null_search.jsonl.gz`, `data/null_triage.jsonl.gz`: every peak and every vetted signal with its gate outcomes.
- Light curves are not stored here; `run_null.py` downloads them again through the shared cache.
