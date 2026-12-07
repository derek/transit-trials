# TTS-0213: re-run of old flatness-only discards on DIPLO 0.8.0 (G dwarfs, southern CVZ)

**Result: no candidate. All 7 old signals still fail on DIPLO 0.8.0.** Each one fails the flatness test again (the light
is not flat between the dips) by a wide margin, and 6 of the 7 also fail the mirror test (the same rhythm is about as
strong in the light curve turned upside down, which is what a smooth wave does and a dip does not). All 7 are already on
NASA's automatic detection lists (TESS-SPOC TCEs). Run 6 Dec 2026, 10:38-11:15 AM Pacific, hourly run (re-run slot).

## What this was
In late November, four hunts of Sun-like (G) stars near the southern pole of TESS's view (TTS-0014, TTS-0017,
TTS-0031, TTS-0038) threw out 7 signals whose **only** failed test was the flatness test `G1_oot`. DIPLO 0.8.0
(`periodic_gates_v10`) made that test less strict (the leftovers between dips may now be up to 10% of the dip, not 3%),
because it was throwing out real planets. So these 7 were the oldest discards that might now survive.

This run also built the list of every such discard: the ledger section "Re-runs on the new DIPLO" (405 signals on 276
stars from the verdicts table, real rows not superseded, only failed `vet.*` test = `vet.oot_chi2`, gates v4-v9; the
list is `/mnt/project-files/hourly-searches/reruns/g1oot_only_signals.csv`). This is its first slice.

## How
- Pre-filter (`tools/prefilter.py`, `data/prefilter.csv`): 0 of 7 on any published list read; all 7 "unlisted, partly
  unmeasured" (SIMBAD was not answering, as all day). Which lists answered: `data/prefilter_sources.json`.
- Search from scratch, 0.5-400 days, on the pinned DIPLO 0.8.0 (`scripts/srch.py`, copied from TTS-0149 with gates v8
  -> v10), on each light curve and on the same light curve turned upside down. TESS-SPOC 2-minute light curves through
  `lccache` (shared cache, MAST).
- Cheap vetting tests `periodic_gates_v10` on every peak, real and upside-down alike (`scripts/triage.py`); cutoff from
  the upside-down run (`pipeline.null_cutoffs`, `scripts/analyse.py`), never below the frozen one.
- Old vs new for each old signal: `scripts/record_rerun.py` -> `data/old_vs_new.csv`.
- The scripts ran in a `work/` folder that is not kept; its outputs are here gzipped (`data/search*.jsonl.gz`,
  `data/triage*.jsonl.gz`, `data/inject.jsonl`).
- 40 planted fake planets (1-4 Earth radii, 0.5-30 d, seed 2213) in these stars' own light curves (`scripts/inject_run.py`,
  `scripts/fakes.py` -> `data/fakes.json`, `data/fakes_by_tmag.json`).

## Old vs new, star by star (`data/old_vs_new.csv`)
| Star | Old search | Period (d) | Old flatness value (cut 3) | New flatness value | New failed tests |
|---|---|---|---|---|---|
| TIC 149422087 | TTS-0014 | 0.53152 | 106.5 | 78.3 | NASA list, secondary, flatness, mirror |
| TIC 150390327 | TTS-0014 | 0.58011 | 36.7 | 52.3 | NASA list, secondary, flatness, mirror |
| TIC 30270183 | TTS-0017 | 0.56458 | 24.1 | 19.5 | NASA list, flatness, mirror |
| TIC 167043194 | TTS-0017 | 1.12732 | 8.5 | 9.2 | NASA list, flatness |
| TIC 140892373 | TTS-0031 | 0.60357 | 30.6 | 30.6 | NASA list, flatness, mirror |
| TIC 142142488 | TTS-0031 | 0.56751 | 48.8 | 48.8 | NASA list, flatness, mirror |
| TIC 349269701 | TTS-0038 | 0.51640 | 18.8 | 18.8 | NASA list, flatness, mirror |

The new size bar did not matter for any of them: they fail the main flatness number (must be under 3) and its
red-noise version as well, so the 10% allowance never came into play. Depths are 48-108 ppm (parts per million).

## Upside-down run and cutoff (`data/numbers.json`)
83 upside-down peaks and 70 real peaks were vetted. Three upside-down signals passed every other test, two of them
being the upside-down copies of these stars' own waves (TIC 150390327 at 0.5801 d, score 97.3 per season; TIC 30270183
at 0.5646 d, 65.1 all data). They set this sample's cutoffs at 97.3 (per season) and 65.1 (all data), far above the
frozen 12.0 and 14.86. No real signal is above them; under the frozen cutoffs every real signal still fails a test.

## Planted fakes (`data/fakes.json`, `data/fakes_by_tmag.json`)
- Found above this sample's cutoff: 22 of 40 (55%, 95% range 40-69%); passed every cheap test too: 21 of 40 (38-67%).
- For comparison, above the frozen cutoff: 32 of 40 (65-90%).
- By brightness (TESS magnitude): 9.0-9.5: 6 of 10; 9.5-10.0: 1 of 6; 10.0-10.5: 15 of 20; 10.5-11.0: 0 of 4.
  The two bins under 1 in 4 are one star each, TIC 30270183 and TIC 142142488: **unmeasured for this search** (too
  little sensitivity to tell). The cause here is the high cutoff set by the stars' own waves, not faintness.

So the negative is a fair one for the 5 other stars, and only a re-check, not a new search, for all 7.

## Verdicts table
Runs `2026-12-06_rerun-g1oot-gdwarfs-south-cvz_514b80` (old signals, new tests), `_009935` (real screening) and
`_44d790` (upside-down). The old `vet.oot_chi2` rows of 6 stars are marked superseded (the 3% bar was replaced as too
strict). TIC 349269701's old row is left as it was: `vd.supersede` can only pick a whole star in that run, which would
also hide an unrelated 46.04-day signal's rows. TRICERATOPS: not needed (nothing survived).

## Hunch
A hunch, not a finding: all 7 old discards sit at nearly the same period, 0.52-0.60 days (one at 1.127 d, twice 0.564),
are tiny smooth waves of 48-108 ppm, and are all on NASA's detection lists (`data/old_vs_new.csv`). Sun-like stars that
spin twice a day are rare, so 7 of them at one period in one patch of sky looks more like a shared pattern in the
2-minute data of the southern CVZ than like 7 fast-spinning stars. A count of NASA's detections there by period would test it.

## Suggested test improvements
None new. The run adds numbers to an existing finding (smooth waves set the upside-down cutoff): here the waves of
2 of 7 stars raised the cutoff from 14.86 to 65.1 and from 12.0 to 97.3, and planted fakes found fell from 32 of 40
(65-90%) at the frozen cutoff to 22 of 40 (40-69%); likely, on a 7-star sample.
