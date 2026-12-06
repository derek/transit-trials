# TTS-0215: re-run of old flatness-only discards on DIPLO 0.8.0 (nearest stars and long-period northern CVZ)

**Result: no candidate. 17 of the 18 old signals still fail on DIPLO 0.8.0; the 18th is the known planet pi Mensae c,
which the old flatness test had wrongly thrown out and which now passes it.** All 18 were found again at the same period
(one at half of it). The 16 others fail the flatness test again (the light is not flat between the dips) and most
fail other tests too; 12 of the 17 stars are on NASA's automatic detection lists (TESS-SPOC TCEs) at that period. A second known planet in the
slice, L 98-59 c, still fails the flatness test on 0.8.0. Run 6 Dec 2026, 11:39 AM-12:01 PM Pacific, hourly run
(re-run slot).

## What this was
Two November hunts threw out 18 signals on 17 stars whose **only** failed test was the flatness test `G1_oot`: the
search of every star within 20 parsecs (TTS-0070, 16 signals) and the long-period search of Sun-like stars TESS watches
all year near the north ecliptic pole (TTS-0061, 2 signals). DIPLO 0.8.0 (`periodic_gates_v10`) made that test less
strict (the leftovers between dips may now be up to 10% of the dip, not 3%) because it was throwing out real planets.
This is the second slice of the ledger list "Re-runs on the new DIPLO"
(`/mnt/project-files/hourly-searches/reruns/g1oot_only_signals.csv`; slice: `data/old_signals.csv`).

## How
- Pre-filter (`tools/prefilter.py`, `data/prefilter.csv`): 4 of 17 stars are on a published list: TIC 261136679 is
  HD 39091 (pi Mensae, known planets), TIC 307210830 is L 98-59 (known planets), TIC 199574211 and TIC 362104293 are on
  the TESS eclipsing-pair catalogue (Prsa+2022; 362104293 also a community TOI). They were kept on purpose, as checks
  of known objects, because their old signals are on this list. The other 13 are "unlisted, partly unmeasured" (SIMBAD
  did not answer, as all day). Which copy answered for each list: `data/prefilter_sources.json` (TIC positions from
  VizieR Harvard; Gaia DR4 lists from the Heidelberg and ESA copies).
- Search from scratch, 0.5-400 days, on the pinned DIPLO 0.8.0 (`scripts/srch.py`, the TTS-0213 template), on each
  light curve and on the same light curve turned upside down. TESS-SPOC light curves through `lccache` (shared cache,
  MAST).
- Cheap vetting tests `periodic_gates_v10` on every peak, real and upside-down alike (`scripts/triage.py`); cutoff from
  the upside-down run (`pipeline.null_cutoffs`, `scripts/analyse.py`), never below the frozen one.
- Old vs new for each old signal: `scripts/record_rerun.py` -> `data/old_vs_new.csv`.
- 40 planted fake planets (1-4 Earth radii, 0.5-30 d, seed 2215) in these stars' own light curves
  (`scripts/inject_run.py`; `scripts/fakes.py` -> `data/fakes.json`; `scripts/fakes_tmag.py` -> `data/fakes_by_tmag.json`).
- The scripts ran in a scratch folder that is not kept; its outputs are here gzipped (`data/search*.jsonl.gz`,
  `data/triage*.jsonl.gz`, `data/inject.jsonl`).

## Old vs new, signal by signal (`data/old_vs_new.csv`)
Flatness value: must be under 3 (or its red-noise version under 3 with leftovers under 10% of the dip on v10).

| Star | Old search | Period (d) | Old flatness | New flatness | New failed tests |
|---|---|---|---|---|---|
| TIC 362104293 | TTS-0061 | 28.963 | 12.0 | 2015.7 | NASA list, flatness, size (eclipsing pair, 2.6% deep) |
| TIC 376848173 | TTS-0061 | 0.73645 | 21.1 | 21.1 | NASA list, flatness, mirror |
| TIC 42515308 | TTS-0070 | 2.30451 | 51.7 | 51.7 | flatness, mirror, size, duration |
| TIC 63781635 | TTS-0070 | 60.608 | 7.1 | 7.1 | odd/even, second dip, flatness |
| TIC 115242300 | TTS-0070 | 0.64219 and 0.64256 | 73.5, 70.8 | 73.5 | NASA list, flatness, size, duration |
| TIC 116014094 | TTS-0070 | 1.14500 | 4.4 | 4.4 | NASA list, flatness |
| TIC 147018085 | TTS-0070 | 3.08844 | 3.3 | 3.3 | NASA list, flatness, size, duration |
| TIC 197251248 | TTS-0070 | 0.54805 | 189.2 | 177.4 | flatness, size, duration |
| TIC 198151134 | TTS-0070 | 180.15 | 3.7 | 3.7 | second dip, flatness |
| TIC 199574211 | TTS-0070 | 0.63420 | 92.5 | 104.5 | NASA list, flatness, size, duration (known eclipsing pair) |
| TIC 219038788 | TTS-0070 | 149.32 | 3.7 | 3.7 | second dip, flatness |
| TIC 261136679 | TTS-0070 | 6.26783 | 3.8 | 3.9, **passes on v10** | already known only (pi Mensae c, a known planet) |
| TIC 307210830 | TTS-0070 | 2.25312 | 5.0 | 5.0 | already known, flatness (L 98-59 c, a known planet) |
| TIC 316627328 | TTS-0070 | 0.58541 | 18.9 | 18.9 | NASA list, flatness |
| TIC 323485429 | TTS-0070 | 0.85643 | 10.8 | 6.0 | NASA list, flatness, size, duration |
| TIC 338262765 | TTS-0070 | 0.73096 | 12.8 | 12.8 | NASA list, flatness, mirror |
| TIC 449046160 | TTS-0070 | 1.68729 (found at 0.84329) | 7.0 | 19.8 | NASA list, second dip, flatness, echo |

The two long signals on bright stars (TIC 198151134 at 180 d and TIC 219038788 at 149 d, 358 and 441 ppm) now also
fail the second-dip test, which a planet's dip does not show. TIC 63781635 is a flaring red dwarf (VSX, BY Dra/UV Ceti
type) and its 60.6-day signal fails odd/even and second-dip too.

## Upside-down run and cutoff (`data/numbers.json`)
162 upside-down peaks and 225 real peaks were vetted. **No upside-down signal passed every other test**, so this sample's
cutoffs stay at the frozen values (12.0 per season, 14.86 all data). Above them: 45 real signals on 16 stars; 25 match a
known object or NASA detection (11 stars) and the other 20 (10 stars) all fail a cheap test (flatness 10, second dip 7,
odd/even 2, depth consistency 1, first failure). None of the 20 fails only the flatness test on v10.

## Planted fakes (`data/fakes.json`, `data/fakes_by_tmag.json`)
- Found above the cutoff: 24 of 40 (60%, 95% range 45-74%); passed every cheap test too: 19 of 40 (33-63%).
  Of the 24 found, 4 failed the flatness test first (17%, 7-36%) and 1 the single-dip test.
- By brightness (TESS magnitude): 7.0-8.0: 5 of 5; 9.0-9.5: 7 of 7; 10.0-10.5: 2 of 8; 10.5-11.0: 3 of 6;
  11.0-11.5: 0 of 1; 12.0-12.5: 7 of 10; 14.5-15.5: 0 of 3.
  Bins under 1 in 4 are **unmeasured for this search** (too faint or too few fakes to tell): TIC 323485429,
  TIC 199574211 and TIC 147018085. TIC 42515308 and TIC 261136679 drew no fakes (random choice of star), so their
  sensitivity is not measured either.

## Verdicts table
Runs `2026-12-06_rerun-g1oot-nearby20pc-lp-north-cvz_6b8db3` (old signals, new tests), `_33d1fb` (real screening)
and `_418a7c` (upside-down). The old `vet.oot_chi2` rows of 5 stars (TIC 116014094, 147018085, 199574211, 219038788,
323485429) are marked superseded (the 3% bar was replaced as too strict). The other 12 stars' old rows are left as they
were: `vd.supersede` can pick only a whole star in a run, and on those stars it would also hide other signals' rows.
TRICERATOPS: not needed (nothing survived).

## Hunch
Hunch: none this run.

## Suggested test improvements
None new. The run adds numbers to the existing flatness-test (`G1_oot`) finding in the ledger, with the confidence
**likely** on this small sample: of the two known planets in the slice, DIPLO 0.8.0 now keeps pi Mensae c (flatness 3.9,
passes under the 10% rule) but still throws out L 98-59 c (flatness 5.0, limit 3, 632 ppm), and 4 of 24 found planted
fakes still fail flatness first (7-36%). The cost side: no upside-down signal and no unknown real signal in this sample
failed only the flatness test, so a looser test would have let nothing extra through here (0 of 162 upside-down peaks).
A fix must not be designed on these two stars (they are known planets; AGENTS.md `motivated_by` rule).
