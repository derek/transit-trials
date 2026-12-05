# TTS-0177: Does Gaia DR4 see the third stars our eclipse timing found?

**Result: yes, for the ones that could be checked. 7 of the 14 timed pairs that Gaia DR4 gives a long wobble orbit have a Gaia period within 25% of the period we measured from TESS eclipse times alone (5 within 5%). Shuffled periods give about 3 (about 1 at 5%). No new case: 4 of the 7 were already known, 2 are classic, heavily studied eclipsing stars, and 1 is a lead.**

## In plain words

When two stars eclipse each other, their eclipses keep time like a clock. If a third star circles the pair, the clock runs early and then late, with the third star's orbit period. In earlier searches ([TTS-0002](../TTS-0002/), [TTS-0060](../TTS-0060/), [TTS-0074](../TTS-0074/), [TTS-0090](../TTS-0090/)) we timed 2,614 eclipsing pairs with TESS and wrote down 100 timing orbits for possible third stars, some before Gaia's new data release on 2 December 2026.

Gaia DR4 is a second, independent way to see the same thing: it watches the pair's position on the sky for 5.5 years, and a third star makes the pair wobble. So we asked a simple question: where Gaia and TESS both have something to say about the same pair, do they agree?

## What was done

1. Sample: every pair timed in those four searches (2,614, [`data/sample.csv`](data/sample.csv)).
2. Gaia DR4 id for each, by position and brightness from the DR4 bulk files (2,614 matched; [`data/dr4_ids.csv`](data/dr4_ids.csv)). Source: ESA's Gaia DR4 bulk Parquet files (cdn.gea.esac.esa.int); TAP was not needed. TIC positions via MAST.
3. Pulled Gaia DR4 rows for these stars from four tables: two-body orbits (590 rows), acceleration solutions (90), multiple orbits (17) and Gaia's own eclipsing-binary list (322). A fifth table (plain astrometry noise, RUWE) was not pulled: unmeasured.
4. For each two-body orbit we asked which orbit it is. A Gaia period equal to the pair's own eclipse period (or half or double) is the inner pair, not a third star (439 rows). A long, different period is a wobble from something else ([`data/twobody_match.csv`](data/twobody_match.csv)).
5. Compared each long Gaia period with the third-star period we had fitted from TESS. Upside-down check: shuffle the TESS periods among the pairs 5,000 times and count matches again.

## Results

| Question | Count | Source |
|---|---|---|
| Pairs timed in the four searches | 2,614 | `data/sample.csv` |
| Matched to a Gaia DR4 source | 2,614 | `data/dr4_ids.csv` |
| With a Gaia two-body orbit row | 590 rows (inner pair 439 rows; 151 other rows, long (over 100 d) ones on 93 stars) | `data/twobody_match.csv` |
| With a Gaia acceleration solution | 90 stars | `data/dr4_nss_acceleration_astro.csv` |
| Fitted TESS third-star orbit covered by the data and also a long Gaia orbit | 14 stars | `scripts/chance.py` |
| Of those, Gaia period within 25% of ours | **7** (Wilson 95% range 27-73%); shuffled mean 3.3, 95th percentile 6, P(at least 7) = 1% | `scripts/chance.py` |
| Within 5% | **5**; shuffled mean 0.9, 95th percentile 3, never above 4 in 5,000 | `scripts/chance5.py` |

The seven: TIC 261746657 (Gaia DR3 already had its orbit, Czavalinga+2023), TIC 255921197 (case TTC-0027), TIC 418292424 (case TTC-0033; DR4 also lists the outer orbit at 1,358 d against our 1,350 d), TIC 164557531 (Kepler triple KIC 10583181, published), TIC 364186087, TIC 40244907 (WW Cyg) and TIC 417728778 (AS Cam). WW Cyg and AS Cam have over a century of literature each; the look-up lists 169 and 177 papers, which I did not read in full, so I do not call them new. TIC 364186087: DR4 orbit 1,019 d (significance 45), ours 1,110 +/- 83 d; the look-up found no triple-star paper, only catalogue rows (Gaia DR3 acceleration, TESS EB catalogue) ([`data/literature/`](data/literature/)). It is a **lead (Unconfirmed signal)**, not a case: TRICERATOPS does not apply (eclipsing pair), no ground check done.

Accelerations: 4 of the 32 timing orbits too long for our data to cover have a Gaia acceleration solution (12.5%), against 84 of 2,514 other timed pairs (3.3%), Fisher p = 0.02. Small numbers.

Gaia's own eclipsing-binary list has 322 of our pairs; 275 have a Gaia period within 1% of ours (or half or double). The rest were not examined.

## Not done (unmeasured, never a pass)

- Pairs where Gaia has a long orbit and we have no timing fit (about 80 stars, plus Gaia triple solutions such as TIC 38215399 with an 869 d outer orbit and TIC 265274458 with a 57 d outer orbit): queued for a timing test at Gaia's period.
- RUWE table, TRICERATOPS and ground-survey checks.
- Intro and this README were written by hand, not by Haiku.

## Hunch

Hunch, not a finding: the TESS timing method found real outer orbits, because Gaia, which never saw our numbers, independently measured about the same period for half of the pairs where it could. If so, the many timing signals that Gaia has no orbit for are not necessarily wrong; Gaia only fits a solution for a small share of stars. What would test it: time the pairs at Gaia's outer periods. Numbers: `scripts/chance.py` output above.

## Suggested test improvements

None. This run changed no test; the shuffled-period check gave a clear separation (5 matches within 5% against at most 4 by chance).
