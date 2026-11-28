# Circumbinary planet hunt: 282 eclipsing binaries, clean negative

*Run 2026-11-26 by Claude (model claude-opus-5-5) for Derek. Numbers recomputed from the files in `data/` (see `numbers.md`).*

## In plain words

Some planets orbit **both** stars of a close binary (like Tatooine). When such a planet crosses in front of one of the stars it makes a small dip in brightness, but unlike an ordinary planet the dips do **not** come at a fixed rhythm: the stars move around each other, so the timing and length of each dip wander by hours to days.

We looked for such dips in the 280 eclipsing binaries in the TESS southern continuous-viewing zone (the patch of sky TESS watches almost all year; same stars as the hidden-third-star search, median 21 TESS sectors (about 19 months) of 2-minute data each, 6,166 star-sectors in all; 281 of the 282 stars could be searched) plus our own two new binaries (TIC 53820968, TIC 64143368). For each star we cut out the binary's own eclipses, removed its other regular brightness changes, and searched what was left for dips of 2 to 15 hours.

**Result: no new circumbinary planet candidate.** Four stars produced dips above the cutoff; all four were explained:

| Star | What it was |
|---|---|
| TIC 55652896 | The binary's own eclipses (34.5-day binary). Its eclipse times drift by half a day over the years, so our eclipse cut-out missed them. |
| TIC 396720998 | The binary's own eclipses. Its catalogue period (32.271 d) is slightly wrong; the true period is 32.377 d, so the cut-outs landed in the wrong place. |
| TIC 300446210 | A second, strictly regular eclipse signal every 5.557 days on top of the 7.866-day binary. NASA's pipeline already flagged it (SPOC TCEs 300446210-02 and -04), and both signals sit ~34 arcseconds off the star: a blended background eclipsing binary, not a planet. |
| TIC 350618622 | A camera glitch: one 15-hour dip right after a data gap at BTJD 3062.5-3062.85, during which 33 of the 143 sample stars observed then also dip. |

## How sensitive was this? (honestly: not very)

- **The known circumbinary planet in the sample was not detected.** TOI-1338 b (TIC 260128333, a Saturn-sized planet confirmed by Kostov et al. 2020) is in our sample. The search finds its dips (for example at BTJD 1579.0, 3085.4 and 4025.6; see `figures/summary.png`), but each is only 10-12 times the noise, and the combined score of its five best dips (23.7) falls just short of the cutoff (24.1). A planet that big and that well observed being missed tells you the limit of this search.
- **Fake dips:** we put 846 fake dips into the real light curves. Only 21% of the deepest ones (3,500-5,000 parts per million, Jupiter-sized) were detected, 9% at 2,000-3,500 ppm, and almost none below 2,000 ppm.
- **Why so low:** eclipsing binaries are noisy after their eclipses are removed (spots, leftover eclipse edges), the eclipse cut-outs remove a median 23% of each light curve, and dips near those cut-outs and near data gaps are thrown out because that is where false dips live. The cutoffs come from the upside-down (null) run, which is tough on these noisy stars.

So "nothing found" means: no Jupiter-sized circumbinary transits that are easy to see, in these 282 binaries. It does not rule out smaller planets, or planets like TOI-1338 b.

## What we checked on every dip (cheapest first)

E1 not next to a data gap or eclipse cut-out · E2 not at the same time as dips in other stars on the same camera · E3 not a leftover of the binary's eclipses (folded on the binary period, all cycles and nearby cycles) · E4 also in the raw (SAP) flux · E5 no background jump · E6 no star-position shift · E8 shallower than 5% · E9 not part of a strictly regular train of ≥4 dips · E9b not part of a train spaced by whole binary periods · then the noise cutoff from the null run, for single dips and for groups of 2-5 similar dips. Each gate was made to fail on purpose (`scripts/test_cbp_gates.py`, 29 tests pass).

Known-object check: the TOI list (fetched 2026-11-26 02:34 UTC) and CTOI list (02:34 UTC) were matched; the only known circumbinary planet in the sample is TOI-1338 b. The four survivors were all ruled out by cheap checks, so the expensive ones (pixel host fits, asteroid look-up, literature search) were not needed.

## Files

`scripts/` (search, gates, null, injections, verdict writer), `data/` (every dip and its gate results, null and injection results, cutoffs in `threshold.json`), `figures/`, `PROCESS_NOTES.md` (what went wrong and what to fix), `numbers.md`. All results are in the shared verdicts table (sample `circumbinary-cvz-ebs`). Nothing was submitted anywhere.
