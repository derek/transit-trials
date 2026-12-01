# TTS-0057: blind test of the vetting pipeline

**Result (29 Nov 2026): the pipeline did not pass its blind test.** It let no false positive through
(all 20 ruled out), but it also ruled out 14 of the 20 real planets and kept only 2, so it did not keep clearly more
real planets than false positives (pass mark C1 missed; C2, no false positive at "Strong candidate", met). Full
numbers, every star and the four alternative ways of counting: [RESULTS.md](RESULTS.md).

## What the result means

- **A "Vetted" from us is worth something; a "Ruled out" is not, yet.** Both signals the pipeline kept were real
  planets, and none of the 20 false positives got past it. But 14 of the 20 ruled-out real planets show that being
  ruled out by our cheap checks is weak evidence that a signal is not a planet.
- **It sorts by throwing out almost everything.** Kept: planets 2 of 20 (10%, 95% range 3-30%), false positives
  0 of 20 (under 15%). The difference, +10 points, has a 95% range of -8 to +30 points, which includes zero.
- **One check does most of the damage.** The "light is flat between dips" check (G1_oot) ruled out 8 real planets
  and 10 false positives: it fires on both about equally, so it is not telling them apart. Next: the
  secondary-eclipse check (3 planets), the seasons check (3), "one dip carries the signal" (2) and LEO-Vetter (2).
  Many of the planets here are hot Jupiters (12 of 20 were giant-sized), whose own glow and second eclipse are real
  and trip these checks, as the giant-gate study (TTS-0054) already found. The 8 smaller planets did no better:
  none kept, 6 ruled out, 2 not settled.
- **Past "nothing found" searches may have missed planets.** Most of our searches rely on the same cheap checks.
  This sample is mostly giant planets around Sun-like stars, not the small planets around red dwarfs those searches
  look for, so it does not say how many they missed, only that the checks lose real planets far more often than
  the planted fakes suggested.
- **No rule may now be tuned on these 40 stars.** They are spent as a blind test; any fix must be checked on fresh stars.

Unchanged by the two corrections and the Gaia question: the result fails C1 every way it is counted
(RESULTS.md). One more note: TRICERATOPS stopped with an error on two signals (BT-37, BT-40, both real planets,
both "not settled" for another reason anyway); the Gaia archive was down for maintenance during part of the run,
but no test result was lost to it.

## Re-score with the flatness fix (30 Nov 2026): not a fresh blind test

**Result: the flatness fix changed no call on these 40 stars, so the pipeline still misses C1.** Re-judged with the
method on main after the fix (commit `bb6319a`: `periodic_gates_v7`, notch cleaning for strongly variable stars,
`deep_tests_v6`, PR #250): real planets kept 1 of 20 (5%, 95% range 1-24%), false positives kept 0 of 20, all 20
ruled out; C1 +5 points (95% range -12 to +24), MISS; C2 pass. Full table: [RESCORE_v7.md](RESCORE_v7.md).

This is **not a fresh blind test.** The fix was made after this test's result was known, although none of these 40
stars or their labels were used to build or check it. Only a new blind sample can test the fixed method fairly.

- **Why nothing changed.** Of the 8 real planets the flatness check (G1_oot) threw out, 6 are giant-sized, and
  giant-sized signals are judged by `giant_gates_v1`, which still has the old flatness rule. The fix only changed the
  small-planet gates. The 2 smaller planets still fail it under the new rule: BT-12's leftovers are 4.5% of the dip
  (the cut is 3%), and BT-33's red-noise score is 9.4 (the cut is 3).
- **One planet dropped from Vetted to Not settled for time, not for a test.** BT-28's false-positive check
  (TRICERATOPS, 20 runs) took 3 h 40 min in the first run; this time it passed the 4-hour limit per star twice, so
  it is "not settled". BT-11 timed out the same way (it was "not settled" before too, for an unmeasured shape test).
  The Gaia archive was down for maintenance during much of the run, which slows that check.
- **The only other difference:** BT-19 no longer fails the secondary-eclipse check, but still fails flatness.
- **Looked at after the labels were known (not a result, and not to be used for tuning):** if the new flatness rule
  also applied to giant-sized signals, it would let 4 real planets (BT-06, BT-19, BT-26, BT-36) and 1 false positive
  (BT-05) past the flatness check, with no other cheap check failing; how they would fare in the deep tests is not
  measured. Extending the fix to the giant gates would have to be scored on the deep scorecard and on fresh stars,
  never on these 40.

Per-star results: `/mnt/project-files/blind-test/TTS-0057/rescore-v7/stars/`; numbers in
`data/numbers_rescore_v7.json` (both written by `scripts/run_blind.py` and `scripts/score.py` with the environment
settings in [RESCORE_v7.md](RESCORE_v7.md)).

## In plain words

We want to know whether our vetting really tells real planets from look-alikes, or only seems to. So we hand it
40 dip signals that NASA's follow-up teams have already settled, 20 real planets and 20 false positives (two stars
eclipsing each other, a neighbouring star's eclipse leaking into the pixels, and so on), mixed together, without
telling it which is which. It judges each one exactly as it would judge a new find. Only after all 40 are done do
we open the answer key and count how often it was right, and wrong, in each direction.

Three things make it a fair test:

1. **The rules came first.** What counts as a pass was written down and fingerprinted (SHA-256) before any star was
   chosen: [prereg/PREREGISTRATION.md](prereg/PREREGISTRATION.md). The random draw is seeded from that fingerprint,
   so the rules can't be changed afterwards without changing the stars.
2. **Fresh stars.** Only stars that none of our cutoffs, scorecards or earlier checks have used are eligible
   (241 planets and 333 false positives qualified; funnel in [data/draw.json](data/draw.json)). The held-out half
   they come from was used once before, only by Gaia tests, so results are also given with those tests off.
3. **The judge can't see the answers.** The run reads [data/sample.csv](data/sample.csv) (star and dip timing only).
   The answer key sits outside the repo; only its fingerprint is here ([prereg/HASHES.txt](prereg/HASHES.txt)), and
   the scoring script refuses to run if the key was changed. The method is frozen at commit `98dc7a9`.

The pass marks: the pipeline must keep clearly more real planets than false positives (C1), and no false positive
may reach "Strong candidate" (C2). Three more marks say how well it sorts (C3-C5). With 20 stars per group every
fraction has a wide error range (about plus or minus 20 points), and the results will say so.

Two corrections were made after the draw and before any run; both are reported both ways
([prereg/DEVIATIONS.md](prereg/DEVIATIONS.md)).

## Files

| File | What |
| --- | --- |
| `prereg/PREREGISTRATION.md` | question, frozen method, sample rules, pass marks |
| `prereg/HASHES.txt` | fingerprints of the rules, the sample and the sealed key |
| `prereg/DEVIATIONS.md` | changes after the draw, with reasons |
| `scripts/pick_sample.py` | eligibility funnel, seeded draw, writes the sample and seals the key |
| `scripts/run_blind.py` | runs the frozen pipeline, one star per process, saving after each star |
| `scripts/run_tonight.sh` | sets up a fresh cloud machine and starts or resumes the run |
| `scripts/score.py` | opens the key once all 40 are done and writes `RESULTS.md` |
| `RESULTS.md`, `data/numbers.json` | the scored result (written by `score.py`) |
| `RESCORE_v7.md`, `data/numbers_rescore_v7.json` | the 30 Nov re-score with the flatness fix (not a fresh blind test) |
| `data/sample.csv` | the 40 blind signals (no labels) |

Per-star results: `/mnt/project-files/blind-test/TTS-0057/run/stars/` (project folder, not the repo).
Re-create the draw: `python3 scripts/pick_sample.py --small-key <answer_key_small.jsonl.gz> --verdicts <verdicts.pkl>
--toi <toi.pkl> --dry-run` (the inputs as of 28 Nov 2026; the TOI list was fetched 2026-11-28T04:12Z).

Actual run (29 Nov, 04:24-16:57 UTC with one machine reset): 8.0 hours of work in total; median 0.2 minutes per star
(most were ruled out by a cheap check), longest 221 minutes (`data/numbers.json`, `seconds`).
Expected beforehand: about 1 to 1.5 days on one process. Measured in the smoke test on two stars outside the
sample (28 Nov): 5-23 minutes of search and deep tests per star, and about 4 minutes per TRICERATOPS run, so
about 85 minutes for the 20 runs on each signal no kill test ruled out.

A fresh machine needs TRICERATOPS and LEO-Vetter installed and the TRICERATOPS dependency pytransit patched for
numpy 2 (`scripts/patch_pytransit.py`; without it every TRICERATOPS score silently comes back unmeasured).
`scripts/run_tonight.sh` does all of this and refuses to start if TRICERATOPS still does not import.
