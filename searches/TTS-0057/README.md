# TTS-0057: blind test of the vetting pipeline

**Status (28 Nov 2026): set up, not run yet.** The sample is drawn and the answer key is sealed; the run is
scheduled in the cloud for tonight. No result exists yet, so nothing here says how the pipeline did.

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
| `data/sample.csv` | the 40 blind signals (no labels) |

Per-star results: `/mnt/project-files/blind-test/TTS-0057/run/stars/` (project folder, not the repo).
Re-create the draw: `python3 scripts/pick_sample.py --small-key <answer_key_small.jsonl.gz> --verdicts <verdicts.pkl>
--toi <toi.pkl> --dry-run` (the inputs as of 28 Nov 2026; the TOI list was fetched 2026-11-28T04:12Z).

Expected run time: about 1 to 1.5 days on one process. Measured in the smoke test on two stars outside the
sample (28 Nov): 5-23 minutes of search and deep tests per star, and about 4 minutes per TRICERATOPS run, so
about 85 minutes for the 20 runs on each signal no kill test ruled out.

A fresh machine needs TRICERATOPS and LEO-Vetter installed and the TRICERATOPS dependency pytransit patched for
numpy 2 (`scripts/patch_pytransit.py`; without it every TRICERATOPS score silently comes back unmeasured).
`scripts/run_tonight.sh` does all of this and refuses to start if TRICERATOPS still does not import.
