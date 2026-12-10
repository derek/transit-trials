# TTS-0299: Fragile pairs step 3, do slow nearby disc pairs share the steepening?

**Result: no lead and no limit, and the shared-steepening idea failed its test. Slow nearby disc pairs (closer than 200 parsecs, sideways speed under 85 km/s) do not show the shortage of widest pairs that the fast pairs of step 2 showed. The slow pairs alone are fitted by ordinary star and tide break-up with one starting slope (p = 0.1). Neither "one shared steepening at birth" nor "one starting slope plus dark objects" fits both samples at once (p under 0.005 in every variation). So step 2's shortage is specific to the fast sample, whatever the cause. It is not evidence for dark objects, and it is not a limit.** Nothing here says dark matter was found.

## What this is (plain words)
Step 2 left two readings of the fast pairs' shortage at the widest separations: pairs are born with a steeper shape, or something breaks the widest ones up. A shared birth shape would show up in slow disc pairs too; dense dark objects would break up pairs in both populations. Slow disc pairs have about five times more break-up by stars, which changes the expected shape. The frozen plan ([PLAN.md](PLAN.md), hash in [HASHES.txt](HASHES.txt)) was written and pushed before any slow-star pair was found. The prediction in it (a shared steepening fits both) was wrong.

## 1. The slow sample, same finder as the pilot
- 3,075,352 DR4 stars closer than 200 pc with parallax over 5 mas, parallax/error above 5 and sideways speed at most 85 km/s from the ESA Gaia archive; 1,969,710 after the main-sequence line. Pair cuts as in [TTS-0286](../TTS-0286/README.md).
- 34,834 pairs. In the three bins used (3,000 to 100,000 AU) 15,799 before and **11,174 after dropping the 5,073 of 31,598 pair stars with a hidden partner** (16%; fast sample 8%).
- Shifted-sky control: false pairs are 0.1%, 0.8% and 7.5% of the pairs in the three coarse bins (3e3-1e4, 1e4-3e4, 3e4-1e5 AU). The bin above 1e5 AU is not used (37% false).
- Planted fakes: 78% to 79% recovered in each bin, flat. (The pilot's fast stars: 70% to 73%.)

| Separation (AU) | 3,000-5,477 | 5,477-10,000 | 10,000-17,321 | 17,321-30,000 | 30,000-54,772 | 54,772-100,000 |
|---|---|---|---|---|---|---|
| Fast pairs (step 2) | 4,510 | 2,993 | 1,689 | 1,008 | 548 | 189 |
| Slow pairs | 4,368 | 2,921 | 1,678 | 999 | 749 | 459 |

The widest bin holds 189 fast pairs and 459 slow pairs, although the two samples are the same size in the inner bins ([data/shapes.png](data/shapes.png)).

## 2. The frozen tests
1. **Slow sample alone, stars and tide only (rule 1):** fits, deviance 10.3, p = 0.10, best starting slope 1.7. So stars alone already explain the slow pairs, and the fast pairs' shortage needs something that the slow pairs do not show.
2. **Joint fit of both samples, 12 counts (rule 2/3):** shared broken starting slope with stars only: deviance 118.7 (p under 0.005); one slope plus dark objects: 64.6 (p under 0.005); both together: 33.8. **None fits.** Across the age and star-density variations of the slow sample (T 3 and 8 Gyr, density 0.05 and 0.2 Msun/pc^3) the deviances are 72 to 120 (broken slope) and 40 to 111 (dark objects). Rule 3 therefore applies: the shared-shape idea fails and no limit is drawn.
3. The dark-object fit prefers a share of 0.1 for both samples together, but it misses the widest bins by -4.8 sigma (fast) and +4.7 sigma (slow), the opposite directions.

## 3. Exploratory, not part of the plan
The slow sample alone with dark objects added allows only a small share, about 1.5% to 5% of the dark matter at 95% (variations: [data/exploratory_slow_alone.json](data/exploratory_slow_alone.json)), because stars already do the break-up there and a dark-object share of 0.1 would visibly steepen the widest bins. **This is not a limit**: rule 4 needs a joint model that fits both samples, and the slow sample's widest bins can be inflated by pairs that are not bound (members of dissolved young groups share motion), which would hide a real deficit. We did not model that. If a later test shows the slow pairs' widest bins are clean, this becomes the most constraining number in the whole series.

## Things to know
- The slow stars' pair finder needed chunking (dense sky areas give tens of millions of candidate pairs); same cuts as the pilot's finder. We did not re-run the pilot's fast-star pairs through the chunked version, so it is checked only by its own control and fakes.
- Ages are not measured: T = 5 Gyr for slow pairs and 10 Gyr for fast ones are assumptions, varied in the table above.
- The model is the step 2 impulse model (equal-mass pairs, one fixed environment); see [TTS-0291](../TTS-0291/README.md).
- Per-visit position refit of the widest pairs (the lean version skipped it), comparison with published limits and real ages are unmeasured.
- Data: ESA Gaia archive TAP (the first download attempts failed on a division by zero in the archive query, fixed by writing the speed cut without a division). Write-up by Claude (Sonnet 5.5).

## What is here
`scripts/`: `s01_download.py`, `finder.py` (chunked), `s02_pairs.py`, `s04_hidden.py`, `s05_sims.py`, `s06_fit.py`, `s07_exploratory.py`, `s08_figs.py`, `disrupt.py`; `data/`: pairs, hidden-partner ids, control and fakes, model tensors, results, figure.

## Suggested test improvements
- Test the slow sample's widest bins for unbound co-moving groups (known young groups, positions on the sky) before using it for a limit.
- Test the fast sample for why its widest bin is short while the slow one is not: the 0.12 mas/yr error rule acts differently on nearby and distant stars; match the two samples in error before comparing shapes.
- Per-visit refit of the widest fast and slow pairs.

Hunt: Q-0135. Hunch: none this run.
