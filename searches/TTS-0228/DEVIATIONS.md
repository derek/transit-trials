# Deviations from the pre-registration

## 7 Dec 2026: folder renamed from TTS-0227 to TTS-0228

The rules were pushed (commit fc7c92b) and the set drawn under the folder name `searches/TTS-0227`, which an hourly hunt
(PR 590) took at the same time. The folder was renamed to TTS-0228 before merging. The pre-registration does not name
its own folder, so its hash (and the seed), the sample, the sealed key and every rule are unchanged; only paths in the
README, GRADING.md, provenance.json and the site entry moved.

## 7 Dec 2026: reusable grading (each group has ten grades per mode, per-star results sealed)

The pre-registration says each group is graded once per mode, by the first release whose plan names it, and is then spent. After set D no never-used confirmed planet is left
(project file `blind-test/SUPPLY.md`), so one grade per sealed group now limits how fast DIPLO's science can be
checked. On 7 Dec 2026, 12:47 AM Pacific, Derek chose reusable grading (decision card, thread "Find more blind test
stars"), before any grade of this set had been read star by star.

What changes: each group may be graded up to **ten times per mode**. Every run of `scripts/score.py` counts,
whichever release or change it grades, a failed or repeated one too; the tool counts them and refuses the eleventh
(`tools/blind_budget.py`). The per-star results are written to the sealed folder (`sealed/per_star/`), not to the
graded folder, and nobody opens them while the group is active. Lifeboat's search-mode grade of group `single` (plan registered 6 Dec 2026, 10:58 PM Pacific) is grade 1 of 10 of that group and mode.

Why this is still honest: a set is used up when people learn which stars failed and then, even without meaning to,
shape the next fix to those stars. Totals alone tell far less, so the same stars can grade several changes before
that knowledge adds up. The budget of ten is a judgement, not a proof, so there is a wear check: when a newer sealed
set exists, a release graded on both is compared, and if this set does better with 95% ranges that do not overlap,
it is retired. A group is also retired when its budget is used or when anyone opens its per-star results. A
retired group is never graded again, and only then may its stars be studied.

What does not change: the plan registered before the run, the two modes, totals only, no tuning, every line
reported with its 95% range. No star, quota or hash changed. Rules: [docs/BLIND_TESTS.md](../../docs/BLIND_TESTS.md#reusable-grading-from-7-dec-2026).
