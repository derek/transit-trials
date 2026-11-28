# Planets around Sun-like stars in the southern continuous-viewing zone, third slice (clean negative)

**In plain words:** this is the third batch of the Sun-like stars that TESS watches almost non-stop near the
south ecliptic pole. We searched 60 more of them for small, regular dips a planet would make. Every strong signal
was either already known to NASA, failed the cheap light-curve checks, or sat below this sample's own noise
level. The four known TESS candidates in range that the search could see were found. **No new planet candidate.**

Run 27 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search. Slices 1 and 2 are
[`../gdwarf-south-cvz-2026-11-26/`](../gdwarf-south-cvz-2026-11-26/) and
[`../gdwarf-south-cvz-s2-2026-11-26/`](../gdwarf-south-cvz-s2-2026-11-26/). This is the first slice of this
sample run with today's fixed flatness check (PR #44) and gates v5.

## What was searched

| | |
|---|---|
| Planned | rows 131-260 of slice 1's `data/not_yet_searched.csv` (same 637-star sample: TIC dwarfs 5,300-6,000 K, T mag < 11, within 10° of the south ecliptic pole), 6.7°-8.0° from the pole: `data/planned_rows131-260.csv` |
| Searched | **60 of the 130** (`data/sample.csv`). These stars have 30-60 sectors each and took ~1.7 min per star (real + upside-down), twice the time planned, so the search was stopped at the time box. The other 70 (`data/not_searched_rest.csv`) go back to the hourly queue; nothing was recorded for them |
| Overlap with other runs | 27 of the 130 had a `search.screened` row in the verdicts table, all from the single-dip search (a different test); none had a repeating-dip search |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`); no download errors |
| Method | shared toolkit `tools/transit` at main `e3065c6`, periods 0.5-100 days; gates `calibration/periodic_gates_v5.yaml` (unchanged); signals that reuse a stronger signal's dips (`dup_of`) are counted as copies |
| Known-object lists | TOI list fetched 2026-11-26T02:34:21Z, CTOI list 2026-11-26T02:34:22Z, SPOC TCE table from the shared cache; period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json`, `data/toi_recovery.csv` and `data/injections.json`)

1. **Noise baseline (upside-down null, same 60 stars):** 386 upside-down peaks were vetted. One passed every
   other gate: TIC 141411009 at 3.712 days (SDE 20.4 per season, 26.3 all data). That star varies every
   0.5303 days, and 3.712 days is exactly 7 times that, so the "signal" is an echo of the star's own variation
   (the toolkit already marks it as a copy of the 0.5303-day signal). Following the rule "the cutoff is the higher
   of the frozen value and the best false alarm in our own null", **the cutoffs for this sample rose to 20.4 / 26.3**
   (frozen: 12.0 / 14.86). Raising a cutoff never lets more through; it only makes this slice stricter.
2. **Above the cutoff:** 12 signals on 7 stars. 7 match a TOI or SPOC TCE (4 stars), 3 are copies of a stronger
   signal, **2 are new, and 0 of those passed the cheap gates**, both rejected by the secondary-eclipse check:
   - TIC 294982289, 2.130 days, 115 ppm: the check finds a significant dip halfway between the main ones, which
     a planet would not make (a background binary or stellar variation would).
   - TIC 150322340, 99.3 days: the ~100-day instrument pattern seen in every slice of this sample.
3. **Known TESS candidates (8 on these stars):** TOI-695.01 (21.4 d, SDE 150), TOI-793.01 (54.7 d, a known false
   positive), TOI-1218.01 (13.8 d), TOI-1221.01 (91.7 d, confirmed planet) and TOI-4357.01 (1.81 d, a known false
   positive) were found. TOI-4413.01 (4.47 d) and TOI-2327.01 (82.8 d) were not; TOI-809.01 (183 d) is beyond the
   100-day range.
4. **A weak lead below the bar (not a candidate):** TIC 300013921, 0.959 days, 60 ppm (SDE 15.8 all data,
   signal-to-noise 7.7 against a minimum of 7). It passes every cheap gate and is above the frozen cutoff, but it is
   well below this sample's raised cutoff (26.3), so it is not a candidate. It is also very shallow (about two-thirds
   of Earth's size if real), close to a one-day period, and sits on the host of TOI-793.01, which NASA's team ruled a
   false positive. Worth a look if the gate job decides how copies in the upside-down run should count (below).

## Fake planets (how much this search can see)

24 fake planets (1-4 Earth radii, periods 0.5-30 days, random stars of the slice) were planted in these same
light curves and searched and vetted exactly like the real data (`data/injections.json`, raw rows in
`data/run/inject_*.jsonl`). **19 were found and 12 of those passed the cheap gates.** Every found fake was also
above this slice's raised cutoff (lowest SDE 28.3), so the raised cutoff cost nothing at these sizes.

| Fake planets | Planted | Found | Passed gates |
|---|---|---|---|
| 1-2 Earth radii, under 5 days | 3 | 2 | 2 |
| 1-2 Earth radii, 5-30 days | 6 | 2 | 2 |
| 2-4 Earth radii, under 5 days | 10 | 10 | 5 |
| 2-4 Earth radii, 5-30 days | 5 | 5 | 3 |

Of the 7 found-but-rejected fakes, 5 failed the flatness check (`G1_oot`) first and 2 the spin check (`G1_rot`,
both at periods under 1 day, where the planted dips themselves can look like spin). Compared with slice 2 (old
flatness check: 6 of 50 strong short-period fakes passed), the fixed check lets about half of them through, but it
still costs some. Only 24 fakes, so each number is rough.

## Things this run learned

- **Echoes of a star's own variation can pass the gates in the upside-down run.** TIC 141411009's 7 x 0.5303-day
  echo passed everything, the same "whole multiple of the spin period" weakness found in earlier red-dwarf runs
  (ledger findings), now on a Sun-like star. Real signals marked as copies are already set aside; copies in the
  upside-down run still count toward the noise level. Whether they should is a cutoff rule, so it is logged for the
  gate/scorecard job rather than changed here. Had copies been set aside in the null too, the frozen cutoffs would
  have stood and TIC 300013921 (above) would have passed the cheap gates and gone on to the deep tests.
- **Long light curves are slow:** 30-60-sector Sun-like stars take ~1.7 minutes each (real + upside-down) on 4
  cores and the gate step ~27 minutes for 806 peaks, so about 60 stars fit in an hourly run, not 130.

## What a negative here means (and doesn't)

No strong, clean, new repeating dip below 100 days in these 60 stars' TESS data, at this slice's raised cutoff.
Because the cutoff was raised, this slice is less sensitive to weak signals than slices 1-2. Per-star results are
in the shared verdicts table, sample `gdwarfs-south-cvz-s3` (run ids in `provenance.json`).

## Files

- `data/sample.csv` (60 searched), `data/planned_rows131-260.csv`, `data/not_searched_rest.csv` (70 queued)
- `data/run/search_*.jsonl`, `search_inv_*.jsonl` (search peaks, real and upside-down), `triage*.jsonl` (gates),
  `inject_*.jsonl` (fakes)
- `data/numbers.json`, `data/toi_recovery.csv`, `data/toi_in_sample.csv`, `data/injections.json`
- `scripts/`: `prefetch.py` -> `srch.py K 4` -> `triage.py run` -> `analyse.py run . --record`;
  `inject_run.py K 4 6 27` -> `record_inject.py run injections.json --record`; `toi_recovery.py run toi_recovery.csv`
- Light curves are not stored here; re-fetch with `scripts/prefetch.py` (shared cache).
