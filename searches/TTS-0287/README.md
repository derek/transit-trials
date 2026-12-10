# TTS-0287: Q-0130 pilot, neighbours of nearby Gaia orbit stars tested for hidden companions

**Result: 274 co-moving neighbours of 259 of the 1,969 Gaia orbit stars closer than 40 pc; our own blind velocity search graded 161 of them and found a period signal on 19 (12%). 13 of the 19 repeat a period Gaia has already solved for that neighbour, which checks the search; 5 are not in Gaia's orbit tables at all; none matches the orbit star's own period. The 5 are leads, not detections: Unconfirmed signals.** The shifted-sky control found 1 pair per sky against 274 on the real sky, so the pairing is not chance; it could not give a false-alarm rate for the velocity search (see Limits).

## Idea (hunt Q-0130, follow-up of TTS-0284)
Swarm-type pairs need Gaia to have solved both stars. Here only the first star has an orbit; its co-moving neighbours (any Gaia star within 150 arcsec, G < 13, same distance within 15%, small sideways speed gap, TTS-0254 rule) are tested by us for hidden companions with their per-visit radial velocities, with a shuffled copy of the data as the control on every neighbour.

## Prediction (written before any pair list was read: `PREDICTION.md`)
1. Real sky gives many times more pairs than shifted skies. **Met** (274 against 1 per sky).
2. Fewer than 10% of graded neighbours show a signal beating all shuffled copies, and the real rate only slightly above the shifted-sky rate. **Missed**: 19 of 161 graded is 12% (Wilson 95% range 8 to 18%); the shifted skies had too few neighbours to compare. Counting only the 5 signals Gaia does not already list, it is 3%.
3. Fewer than 10 clean signals that Gaia lists nowhere. **Met** (5).

## What was done (`scripts/`)
- `s01_neighbours.py`: orbit stars = every source in Gaia DR4's two-body or multiple-orbit table with parallax over 25 mas and error under 1 mas (1,969); one small cone query per star (150 arcsec, G < 13) on the ESA Gaia archive. The first plan, a sky-wide join with a G < 9.5 cut, timed out at the archive's 60 second limit (also in sky slices), and an upload crossmatch needs VOTable; the per-star version answered every query except 4 in the shifted skies. Source used: the ESA archive; Heidelberg's copy was not needed.
- `s02_rv_fetch.py`: per-visit radial velocities from ESA's bulk files (`Spectroscopy/RvsEpochParametersSingle`).
- `s03_rv_search.py`: blind search. Visits with valid flag, outlier status 0 and status bits 55 (reblended) and 56 (deblended) clear; at least 12 visits, else unmeasured; uniform frequency grid from 1/span to 1/1.5 d in steps of 1/(5 x span); score = share of variance a constant plus one sinusoid explains; 300 shuffles of the velocities among the visit times (errors travel with them); signal when p is at most 0.01. The score is the variance share, not the raw chi-square, because testing on made-up data showed a raw chi-square drop is inflated when a strong signal is shuffled (a 10-day, 3 km/s test signal was missed). Tested on made-up data: strong signal found at 10.00 d, weak one and pure noise not called.
- `s04_signals.py`: for each signal, Gaia's own orbit periods for the neighbour and for the orbit star.

## Numbers
- Orbit stars 1,969; with a neighbour 259; neighbour pairs 274 (85 closer than 5 arcsec; none of the 19 signals is closer than 5 arcsec).
- Velocity search: 142 none, 19 signal, 113 unmeasured (fewer than 12 clean visits or no velocity data).
- 19 signals: 13 match the neighbour's own Gaia orbit period within 15% (for example 9.063 d against Gaia 9.07, 169.5 d against 169.52, 4.622 d against 4.62), 1 is in Gaia's table at a different period (1,841 d against 2,852 d; longer than the velocity data span), 5 are not in Gaia's orbit tables.
- **The 5 leads** (Gaia DR4 ids; period of our best fit; visits; RUWE): 6093381604489726848 (5.35 d; 47; 14.9), 6536153970619060864 (1.54 d; 21; 41.8), 2055671545182327680 (5.33 d, p 0.007; 16 visits; RUWE 1.0, the only one with a quiet astrometric fit), 571729798584813312 (1,854 d, p 0.007; 39; 20.5), 1937497512876953472 (4.09 d; 38; 36.9). A high RUWE means Gaia's position fit is also unhappy, which fits a companion but also fits a blend with the bright orbit star; the orbit star's own periods (listed in `data/signals.json`) do not match any of the 5.

## Limits
- The control for the pairing is the shifted sky; for the velocity search it is the shuffled copy on each star (1% expected false signals, about 1.6 among 161), not the shifted sky, because the two shifted skies run (0.5 degree east and west) produced only 1 neighbour each and neither could be graded. More shifted skies were not run.
- Only stars closer than 40 pc, neighbours brighter than G = 13: a nearby bright sample, not the whole orbit table (64,578 two-body and 4,971 multiple-orbit stars have parallax over 8 mas).
- 113 of 274 neighbours were unmeasured. 300 shuffles bound p at 0.0033.
- The velocity bits remove visits Gaia flagged as blended; they do not prove a visit is free of the orbit star's light.
- A signal here means the neighbour's velocities vary with a period, not that the pair is bound: the speed tests of TTS-0259/0283 were not run on these pairs.
- Nothing here is called a planet or validated. Fragile pairs (TTS-0286) lists were checked: 1 of the 274 pairs is on its DR4 list (these stars are slow, its are fast).

## Suggested test improvements
- Run the TTS-0259/0283 speed tests on the 19 and on the 5 leads, and an epoch-astrometry refit of the 5 neighbours.
- Draw more shifted skies and a field-star control (random Gaia stars of the same brightness) to measure the false-signal rate directly.
- Extend to parallax over 8 mas (about 70,000 stars) with the bulk files instead of one query per star.

Hunch: none this run. Sources: ESA Gaia DR4 TAP and bulk files, 9 Dec 2026. Write-up by Claude (Sonnet 5.5).
