# TTS-0294: Self-lensing flashes from dark partners in Gaia DR4 binaries (slice 2, line-up filter)

**Result: no flash found in 86 stars, and this search could not have seen one: 0 of 344 planted fake flashes (0.05% to 1%) came back (95% range under 4.3% at each size).** The
upside-down copy contains real deep eclipses, which pushed the cutoff to 137 (short) and 87 (6 h and longer), far above what a flash of this size reaches. So this is *unmeasured*,
not a clean negative. Search run by queue file Q-0072 (hunts/queue/Q-0072.md).

## Idea and prediction (written before the run)
A white dwarf or neutron star passing in front of its partner star bends the partner's light and brightens it for a few hours. Prediction: few or no flashes, because the
last two slices (TTS-0067, TTS-0153) found none; stars with no usable TESS curve count as unmeasured.

## Sample
- The 273 stars of `searches/TTS-0153/data/not_yet_searched.csv` (Gaia DR4 dark-partner orbits, TESS-SPOC full-frame light curves). As the queue file asked, the line-up filter came first
  (`scripts/s06_lineup.py` logic, run on the star list): chance that each star's orbit tilt, within its Gaia error, is edge-on enough for a flash. Sum over the 273 = 17.1 stars
  lined up; **86 stars have a chance above 5%**, and those are the sample (`data/sample.csv`, `data/pool_273.csv` has all 273 with the chance).
- Not done: the 6,796 stars with no BP-RP in the TIC (needs DR4 photometry) and TTS-0067's 923 stars with no SPOC curve (need QLP or TESScut). Both stay in the queue file.
- The prefilter against published lists was not run: every star is a Gaia orbit star by design, and the search looks for brightenings, which no catalogue lists.

## Method (same as TTS-0153, scripts copied from there, unchanged apart from the folder name)
Flip each light curve (2 - flux) so a brightening is a dip, run the single-dip search; the unflipped curve is the upside-down run; same gates (`single_transit_gates_v4`, C0, C2-C10).
DIPLO 0.17.2 (source: pypi-latest, git a58856ff74b4; same as the pin). Light curves from MAST. 86 searched, 0 unmeasured.

## What was seen (`numbers.json`, `data/events.csv`)
- 132 real events, 5 passed the quality gates, **0 above the cutoff** (strongest gated: TIC 212983553, SES 8.8, 2 h, 0.51%; far below 87-137).
- Upside-down: 208 events, 55 passed the gates; cutoffs from them: 137.7 (under 6 h), 87.3 (6 h and longer).
- Fake flashes (`data/inject.jsonl`; one per star and size, duration = predicted flash length): 0.05%: 0/86, 0.1%: 0/86 (neither passed any gate), 0.3%: 24/86 passed
  the gates and 0 beat the cutoff, 1%: 53/86 passed and 0 beat the cutoff. 95% range for 0 of 86: under 4.3%.
- Expected flashes: 57 pulses fall in the TESS data if every star were edge-on; about 7.5 stars lined up and seen (`numbers.json`). Predicted flash sizes: median 0.09% (10-90%: 0.03-0.36%).

## Prediction check
Met: nothing found. But the search is blind at these sizes, so it adds no limit.

## Hunch
Hunch, not a finding: on this kind of star the upside-down run is dominated by real eclipses (the "dark" partner is often a faint pair), so a cutoff built from it is too high for
a 0.1% flash. A cutoff built only from upside-down events that are not deep dips, or from the flat noise level, would be fairer. Same pattern in TTS-0153 (cutoff 297 for short events).

## Suggested test improvements
- **Likely:** the null-set cutoff for brightening searches is set by real deep eclipses, not noise: 0/86 fakes at 1% beat it though 53/86 passed the gates (`data/inject.jsonl`,
  `numbers.json`). Cost of lowering it is not measured here, so treat this as a hunch until it is. Added to the matching finding file.

## Records
Verdicts: runs `2026-12-09_self-lensing-gaia-dr4-dark-companions-s2_431255` (real) and `_937e6d` (upside-down). Rerun: `s02_search.py`, `s03_inject.py`, `s04_analyse.py`, `s05_verdicts.py` in `scripts/`.
