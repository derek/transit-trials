# TTS-0062: when will Gaia have looked? Forecast look times for the Gaia DR4 fake-transit test (partial)

**Result: ESA's public forecast of when Gaia looks at a star matches the real Gaia DR3 data well, so it can stand in
for the unpublished Gaia DR4 look times: for 200 test stars, 97% of the real DR3 brightness points sit on a forecast
look, and 87% of the forecast looks (95% range 86-88%) really became a data point.** Gaia DR4 should therefore hold
about 84 points per star for these stars (median), a little fewer than the 92 our earlier fake-transit test assumed.
The fake-transit test itself, redone with these times, **did not finish inside the hourly time box and is
unmeasured**; it is queued as its own run. This is preparation for the Gaia DR4 searches, not a search: no star was
searched for dips, and nothing was found or ruled out.

## In plain words

Gaia does not watch a star continuously. It spins and sweeps the sky, and a given star is snapped for about 40 seconds
every few weeks, roughly 80 times over the 5.5 years of Gaia DR4 (out 2 December 2026). A planet's dip is caught only
if several snapshots happen to land in it. Our plan for the Gaia DR4 dip search (`discovery-gaia-dr4/PLAN.md` in the
project files) estimated how often that happens with a fake-transit test, but the real look times after May 2017
were not public then, so it used a stand-in: the star's real 2014-2017 times plus a copy shifted three years later.

ESA's Gaia Observation Forecast Tool (GOST, https://gaia.esac.esa.int/gost/) predicts every moment Gaia's telescopes
pass over a given point of the sky, for the whole mission. This run asked it about 200 stars and checked it against
the real Gaia DR3 data of the same stars, so we know how far to trust it.

## What was done

1. **Test stars** (`scripts/s01_select.py`): 200 quiet stars picked at random (seed 5) from the same pool the earlier
   fake-transit test used (1,666 non-candidate stars from the Gaia DR3 brightness files in
   `discovery-gaia-dr4/data/dr3lc/`, error inflation under 1.6). Positions from Gaia DR3 (Heidelberg mirror).
   They are mostly faint: Gaia magnitude 9.5-20.8, median 19.0.
2. **Forecast look times** (`scripts/s02_gost.py`): one GOST request per star (200 of 200 answered, about 4 s each).
   GOST lists every detector crossing; the nine crossings of one pass were grouped into one look (the unit Gaia's
   light curves use) and converted to Gaia's time scale (barycentric TCB days minus 2455197.5, as in the DR3 files).
   GOST covers 2014-07-25 to 2025-07-01; median 189 looks per star over that span.
3. **Check against real data** (`scripts/s03_inject.py`, first part; output `data/check_dr3.csv`): for each star, which
   forecast looks between the start of its DR3 data and 28 May 2017 (the end of DR3) have a real DR3 point within
   7 minutes, and which real points have no forecast look.
4. **Fake-transit test** (`scripts/s03_inject.py`, second part): 2,400 trials (200 per depth of 0, 0.3, 1 and 3%, each
   on three versions of the look times: real DR3, the old shifted copy, and real DR3 + GOST looks from June 2017 to
   20 January 2020 thinned to the star's own measured keep rate). Same search code (`discovery-gaia-dr4/scripts/gaiats.py`),
   depths, periods and seeds as the first test; no-transit trials searched upside down set the cutoff.
   **Unmeasured:** still running at the 55-minute hard stop (each trial on DR4-length data takes about 5 s, three
   times the estimate), so it produced no output. Queued in the ledger as Gaia focus A5b.

## Numbers (from `numbers.json`, recomputed by `scripts/s04_analyse.py` from `data/`)

| | Value |
|---|---|
| Test stars with a GOST answer | 200 of 200 |
| Real DR3 points (after dropping bright outliers) | 9,601 |
| Forecast looks inside each star's DR3 span | 10,707 |
| ... with a real DR3 point within 7 minutes | 9,321 = 87.1% (95% range 86.4-87.7%, counting looks as independent) |
| Real DR3 points with a forecast look | 97.1% |
| Keep rate per star, median (5%-95% of stars) | 89.6% (61-97%) |
| Forecast looks from June 2017 to January 2020, median per star | 46 |
| Expected DR4 points per star, median (DR3 + kept forecast looks) | 84 |
| Points per star in the old shifted-copy stand-in, median | 92 |

The spread between stars (61-97% kept) is much bigger than the statistical range of the total, so a fake-transit test
should thin each star at its own rate, as this run's script does, not at one average rate.

## What it means

- GOST is a good stand-in for Gaia DR4's look times: almost every real point is on a forecast look, and the looks
  that did not become data (13%) are about what Gaia loses to gaps, bright neighbours and processing cuts.
- The old stand-in had about 10% more points per star than DR4 will (92 vs 84) and spaced them as an exact copy of the
  first three years, so it was slightly optimistic. How much that changes the recovery rates is what the unfinished
  fake-transit test measures.
- The test stars are much fainter (median G 19) than the planned first search tier (G 13.5-16.5). The rerun should also
  report the G < 17 stars on their own.

## Files

- `data/templates.csv`: the 200 stars (Gaia DR3 id, DR3 file and row, position, G).
- `data/gost_transits.csv.gz`: every forecast look (star, time, which of Gaia's two telescopes, detector crossings).
- `data/gost_log.csv`: GOST answer per star. `data/check_dr3.csv`: per-star check against DR3.
- `numbers.json`: every number above. `provenance.json`: how this was run.

To rerun: copy `discovery-gaia-dr4/data/dr3lc/*.npz` to `/tmp/dr3lc/`, then `python3 scripts/s01_select.py`,
`s02_gost.py`, `s03_inject.py 200`, `s04_analyse.py`, from this folder.
