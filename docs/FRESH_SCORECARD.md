# Fresh-star scorecard: checking for overfitting

**In plain words.** The "never get worse" scorecard (`tools/scorecard.py`) scores every change on the same fixed
stars. That stops a change from making things worse, but over many changes it can bend the method towards those
particular stars: it gets good at the test rather than at the job. This is called overfitting. The fix is to keep
taking the exam with new questions. Once a month we draw a **fresh set** of stars that nothing in the project has
used, score the current method on them, and compare with the fixed stars. If the fresh stars do clearly worse, the
method has been learning the fixed stars, and Derek is told.

Started 29 Nov 2026 (Derek: "Do it", after asking whether the system can overfit). Code:
[`tools/fresh_scorecard.py`](../tools/fresh_scorecard.py), tests: [`tests/test_fresh_scorecard.py`](../tests/test_fresh_scorecard.py).

## What a fresh set holds

| Kind | How many | What it tests |
| --- | --- | --- |
| Settled planets | 40 | NASA candidates confirmed as planets: does the search find them and do the checks keep them? |
| Settled false positives | 40 | NASA candidates shown to be something else: how many do the checks let through? |
| Upside-down stars | 100 | Light curves flipped, so dips become bumps and any "find" is noise: false alarms |
| Fake-planet hosts | 40 | One realistic fake planet planted in each real light curve: how many are found and kept? |

"Nothing has used it" means: no TIC named anywhere in the repository (cases, searches, scorecard inputs, tests,
calibration files, docs), nothing in the shared verdicts table, not one of the blind test's 40 stars, and not in an
earlier fresh set. Planets and false positives come from the held-out half of the settled-TOI answer key
(`searches/TTS-0011`) and from TOIs settled since. All stars need at least two sectors of TESS-SPOC light curves.

## The rules that keep it honest

1. **Rules and seed first.** Each set's rules are written in its search folder (`prereg/PREREGISTRATION.md`),
   fingerprinted and pushed before the draw. The random seed is taken from that fingerprint, so the rules can't be
   changed after seeing the stars without changing the stars.
2. **Never in the ratchet.** Fresh sets are not part of `tests/scorecard_baseline.json` and no pull request is scored
   on them. A set people tune against stops being fresh.
3. **Totals only while active.** Only the totals go into the repository. Per-star results stay in the project folder
   (`fresh-scorecard/FS-NN/`). Nobody designing or choosing a gate looks at an active set's stars or per-star results;
   if that happens, the set is retired early and the report says so.
4. **The old baseline stays.** The fixed scorecard keeps running exactly as before, so its history stays comparable.
5. **Same method, no special treatment.** A set is scored by the deep scorecard's own job
   (`scorecard._deep_search_triage`), with the same match tolerance, the same copy rule for upside-down signals and
   the same realistic fake generator. Unmeasured is never a find or a pass.

## The comparison

Each fresh line is set against the fixed line most like it, as a rate with its 95% range:

| Fresh line | Fixed line |
| --- | --- |
| planets found and passing | `deep_toi_pass` (of 24) |
| upside-down false alarms | `deep_null_false_alarms` (per 100 stars) |
| fakes found | `deep_phys_inject_found` (of 40) |
| fakes found and passing | `deep_phys_inject_pass` (of 40) |

An **overfitting warning** is raised when the fresh rate is worse and the two 95% ranges don't overlap. With 40
stars per line a range is about plus or minus 15 percentage points, so the test only catches a large gap; a run of
months adds up to more. False positives let through have no matching fixed line, so that number is tracked from
scoring to scoring.

A warning changes no gate by itself. It goes to Derek, and the next change to the gates has to explain it, working on
the retired set (whose stars may then be studied), never on the active one.

## Cadence (monthly)

On the 1st of each month, in the evening cloud slot (8 PM Pacific, see [SCHEDULE.md](SCHEDULE.md)):

1. **End score** of the active set on `main`: `python3 tools/fresh_scorecard.py score searches/TTS-NNNN --label end`.
   Stars that passed at the start and fail now, and the other way round, are counted per line. This shows whether
   the month's changes helped or hurt on stars nobody looked at.
2. **Retire** it: its stars count as used from now on and may be studied.
3. **Write the next set's rules**: copy the last `PREREGISTRATION.md` into a new search folder, change the set name
   (FS-02, ...) and anything that has to change (each change listed at the top), run
   `draw --dry-run` (counts only), then commit and push the rules with their fingerprint in `prereg/HASHES.txt`.
4. **Draw**: `python3 tools/fresh_scorecard.py draw searches/TTS-NNNN`.
5. **Start score** on `main`: `--label start`.
6. A results pull request with both totals, an entry in `site/content/runs.yaml`, a row in `searches/README.md` and a
   line in the history table below.

Each scoring takes about 1 to 1.5 hours on 4 cores (220 jobs, most light curves downloaded fresh). A scoring that
hits an archive outage is re-run (up to three tries on different days); it is never reported as complete with
outage-hit stars counted.

**Supply.** The settled-planet pool is the limit: 85 small settled planets were eligible for FS-01, so FS-02 can
take 40 more and after that each set relies on TOIs NASA settles in the meantime. When fewer than 40 are eligible,
that set's rules say how many it takes, and the wider range is quoted.

## History

| Set | Folder | Drawn | Start score | End score | Warnings |
| --- | --- | --- | --- | --- | --- |
| FS-01 | [TTS-0069](../searches/TTS-0069/README.md) | 2026-11-29 | 29 Nov: planets 25/39 pass, false alarms 1/100, fakes 13/40 found and 11/40 pass, false positives let through 17/40 | due 1 Jan 2027 | none (fakes found closest: ranges just overlap) |
