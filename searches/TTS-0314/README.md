# Ultra-short-period planets, slice 13: the next 150 nearest orange and red dwarfs (no candidate)

**In plain words:** no planet candidate. Some planets orbit so close to their star that a "year" lasts under a day.
This search took the next 150 nearest K and M dwarfs from the queue left by [TTS-0146](../TTS-0146/) (about 29.7
parsecs, 97 light years) and looked for dips repeating every 0.2 to 1 day. 140 stars had a TESS-SPOC light curve; 10
had none and are unmeasured. Nothing new passed every cheap vetting test, and the upside-down copy let nothing through.

Queue file Q-0030. Run 10 Dec 2026 by Claude (model `claude-sonnet-5-5`) for the project lead, on DIPLO 0.20.1 (the
newest official release; the same as the pin; `tools/hunt_diplo.py show` gave no git commit, source `pypi-latest`).
Vetting used `periodic_gates_v11`: v12 (Peel) is still a draft, so it was not used. The scripts are TTS-0146's, with
the gate version changed from v8 to v11.

**Prediction (written first):** few or no survivors, because 12 earlier slices found none. Result: held, zero survivors.

## Numbers (from `data/numbers.json` and `data/inject.jsonl`)

| | |
|---|---|
| Stars picked | 150 (first 150 rows of TTS-0146's `not_yet_searched.csv`), 140 measured, 10 no light curve (unmeasured) |
| Cutoffs | frozen values stand: 12.0 (per season) / 14.86 (all data); no upside-down signal passed the other tests, so nothing raised them |
| Signals above the cutoff | 16 on 4 stars; 2 already on NASA lists (TIC 260004324 at 3.81 d, TIC 25045994 at 0.3135 d, both TCE matches) |
| New signals | 14 on 3 stars (TIC 374356303, 25045994, 220617943) |
| Passed every cheap test | 0. First failures: odd/even depth mismatch 10, too weak once measured 3, secondary eclipse 1 |
| Upside-down run | 0 signals passed every other gate |
| Planted fakes | 48 planted, 45 on measured stars; 34 cleared the cutoff (76%, 95% range 61-86%); 10 also passed every cheap test (22%, 13-36%) |

The 14 new signals are on eclipsing-binary-like stars (TIC 220617943 shows many multiples of one beat, with odd/even
depths that differ), not planets. They failed cheap tests and were not studied further.

## Hunch

Of the 34 fakes that were found, 18 failed the mirror test (G1_mirror) first and only 10 passed every cheap test, so
the cheap tests may be strict for planets this small at these periods. This is a hunch from one sample (see finding
F-0025); no upside-down signal got far enough to show what a looser mirror test would let through.

## Unmeasured, and what this does not show

10 stars have no TESS-SPOC light curve and were not searched. TRICERATOPS and the deep tests were not run because no
signal survived. With 22% of planted planets passing, a clean negative here means "no easy ultra-short-period planet in
these 140 stars", not "none".

## Suggested test improvements

1. G1_mirror may be too strict for small ultra-short-period planets: 18 of 34 found fakes failed it first (53%, 37-69%).
   Cost not measured (no upside-down signal passed the other gates here). Sureness: hunch. Added to finding F-0025.

Sample: `data/sample.csv`; raw: `data/search*.jsonl.gz`, `data/triage*.jsonl.gz`, `data/inject.jsonl`; verdicts
table runs `usp-kmdwarfs-s13` (real and inverted); `provenance.json`. The 5,400 or so stars still unsearched stay in
`../TTS-0146/data/not_yet_searched.csv` (rows 152 onward).
