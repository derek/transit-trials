# TTS-0069: fresh-star scorecard, set FS-01

**Status (29 Nov 2026): drawn, not scored yet.** No result exists, so nothing here says how the method did.

## In plain words

Our "never get worse" scorecard tests every change on the same fixed stars. That can slowly bend the method
towards those stars (overfitting). This set is a fresh exam: 220 stars that nothing in the project had used, scored
with the current method and compared with the fixed stars. If the fresh stars do clearly worse, the method has been
learning the fixed stars rather than the job. The full rules for all sets are in
[docs/FRESH_SCORECARD.md](../../docs/FRESH_SCORECARD.md).

| Kind | Drawn | From how many eligible |
| --- | --- | --- |
| Settled planets (NASA confirmed or known, under 8 Earth radii, 0.5-30 days) | 40 | 85 |
| Settled false positives (same limits) | 40 | 119 |
| Upside-down stars (main-sequence, TESS magnitude 9-13.5) | 100 | first 140 of 260 looked at in a seeded order passed the star rules |
| Fake-planet hosts (one realistic fake each, made at the first scoring) | 40 | (same walk) |

Three things make it fair:

1. **Rules first.** [prereg/PREREGISTRATION.md](prereg/PREREGISTRATION.md) was fingerprinted and pushed (commit
   `39cc511`) before the draw; the seed is taken from its fingerprint ([prereg/HASHES.txt](prereg/HASHES.txt)).
2. **Untouched stars.** 50,872 stars already used by the project were left out: every TIC named in the repository,
   every star in the shared verdicts table, the blind test's 40 stars. Funnel: [data/draw.json](data/draw.json).
3. **Totals only.** While the set is active, only totals go into this folder. Nobody tunes a gate on these stars.

One change after the draw, before any scoring (a label rename; the same stars): [prereg/DEVIATIONS.md](prereg/DEVIATIONS.md).

## Files

| File | What |
| --- | --- |
| `prereg/PREREGISTRATION.md` | rules, comparisons and warning rule, written before the draw |
| `prereg/HASHES.txt` | fingerprint, seed, commit |
| `prereg/DEVIATIONS.md` | changes after the draw |
| `data/fresh_sample.csv` | the 220 stars, their roles and NASA periods (public facts, no results) |
| `data/draw.json` | eligibility funnel, sources of used stars, fingerprints |
| `results/start/`, `results/end/` | totals of each scoring (written by `tools/fresh_scorecard.py score`) |

Re-create the draw: `python3 tools/fresh_scorecard.py draw searches/TTS-0069` with the TOI list of
2026-11-29T05:59Z, the verdicts table of the same morning and the TESS-SPOC target lists for sectors 1-86 (the draw
refuses to overwrite `data/fresh_sample.csv`; move it aside first).
