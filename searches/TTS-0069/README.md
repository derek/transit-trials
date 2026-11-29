# TTS-0069: fresh-star scorecard, set FS-01

**Start score (29 Nov 2026, main at `afd2669`, gates `periodic_gates_v6`): no overfitting warning.** On the fresh
stars the method did as well as on the fixed scorecard stars on every compared line, within chance. The closest
gap is the realistic fake planets: 13 of 40 found on fresh stars against 22 of 40 on the fixed ones, and the two
95% ranges only just overlap. That is worth watching at the end score, not a result on its own.

| Line | Fresh stars (start) | 95% range | Fixed scorecard line | 95% range | Warning? |
| --- | --- | --- | --- | --- | --- |
| Settled planets found and passing | 25 of 39 (64%) | 48-77% | `deep_toi_pass` 16 of 24 (67%) | 47-82% | no |
| Upside-down false alarms | 1 in 100 stars | 0.2-5.4% | `deep_null_false_alarms` 0 in 100 | under 3.7% | no |
| Realistic fakes found | 13 of 40 (33%) | 20-48% | `deep_phys_inject_found` 22 of 40 (55%) | 40-69% | no (ranges overlap) |
| Realistic fakes found and passing | 11 of 40 (28%) | 16-43% | `deep_phys_inject_pass` 15 of 40 (38%) | 24-53% | no |

Not compared (no fixed line measured the same way): settled planets found 33 of 39 (70-93%); settled false
positives found 36 of 40, and **let through** (found and passing every quality gate) 17 of 40 (43%, 29-58%). The
quality gates only look at the light curve; most false positives are told apart later by the pixel test, which
this scorecard does not run.

Unmeasured: 1 of the 40 planets (the archive holds no TESS-SPOC light curve for it, although it is on a target
list), so the planet lines count 39. It is not a temporary outage, so re-running won't change it; it stays
unmeasured. All 40 fakes could be planted. Run time 59 minutes on 4 cores. Source:
[results/start/score.json](results/start/score.json) (totals only; per-star results stay in the project folder
while the set is active). End score due 1 Jan 2027.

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
| `results/start/`, `results/end/` | totals of each scoring and their provenance (written by `tools/fresh_scorecard.py score`) |
| `data/fakes.json` | the 40 fake planets (made at the start score; reused at the end score) |

Re-create the draw: `python3 tools/fresh_scorecard.py draw searches/TTS-0069` with the TOI list of
2026-11-29T05:59Z, the verdicts table of the same morning and the TESS-SPOC target lists for sectors 1-86 (the draw
refuses to overwrite `data/fresh_sample.csv`; move it aside first).
