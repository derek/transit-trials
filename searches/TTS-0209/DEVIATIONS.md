# Deviations from the pre-registration

## 6 Dec 2026: the restless-star release is graded by its change, not its number

The pre-registration names the release under test "0.9", because the roadmap had the restless-star small-dip change
(small dips on restless stars) in that slot. The same day, the dust-corrected star size (diplo PR 131) took the 0.9.0
number, so the restless-star change will ship as 0.10.0 or later. The set was built for that change, not for the
number: it grades **the release that ships the restless-star change**, whatever its number, once per mode, and nothing
else. `scripts/score.py` no longer checks the number; instead the registered plan must contain the line
`Change graded: restless-star small dips`, and the one-grade-per-mode rule is unchanged. The "before" release is the
release just before it. No star, rule, quota or hash changed. Raised by the restless-star thread, which had not opened
the sample or the key.

## 7 Dec 2026: the given-mode grade goes to DIPLO's Silhouette change (the shape test that cannot tell)

The restless-star small-dip change was shelved on 6 Dec 2026 with no fix found in two rounds (derek/diplo
`docs/ideas/restless-stars-small-dips.md`), and no restless-star planets are left to build another set. DIPLO was
never run on this set. On 6 Dec 2026, 11:48 PM Pacific, the project coordinator decided to spend the set's
**given-mode** grade, once, on DIPLO's Silhouette change instead: a shape test that ran but cannot tell a planet from
a big diluted body holds a signal back only while a second star is possible (`deep_tests_v15`, derek/diplo
`docs/SILHOUETTE.md`). Why this set: it is the only sealed set left with small-dip confirmed planets, which is where
the shape test cannot tell; spent set B showed the problem, so it cannot grade the fix.

What changes: `scripts/score.py` accepts a second plan line, `Change graded: shape test that cannot tell
(Silhouette)`, in given mode only. What does not: one grade per mode (the given-mode grade is then spent for every
other change), the plan registered before the run, totals only, no tuning. The search-mode grade is untouched and
still belongs to the restless-star change if it is ever redesigned. The strata were drawn for restless stars, not
for this change: the plan reports the 15 + 15 quiet controls apart from the restless stars, and the fresh and
development-half restless planets apart, as the pre-registration requires. No star, quota or hash changed. Raised
by the Silhouette thread, which had not opened the sample or the key.

## 7 Dec 2026: reusable grading (the set has ten grades per mode, per-star results sealed)

The pre-registration says the set is graded once, for one change, in each of two modes, and is then spent. After set D no never-used confirmed planet is left
(project file `blind-test/SUPPLY.md`), so one grade per sealed group now limits how fast DIPLO's science can be
checked. On 7 Dec 2026, 12:47 AM Pacific, Derek chose reusable grading (decision card, thread "Find more blind test
stars"), before any grade of this set had been read star by star.

What changes: the set may be graded up to **ten times per mode**. Every run of `scripts/score.py` counts,
whichever release or change it grades, a failed or repeated one too; the tool counts them and refuses the eleventh
(`tools/blind_budget.py`). The per-star results are written to the sealed folder (`sealed/per_star/`), not to the
graded folder, and nobody opens them while the set is active. Silhouette's given-mode grade (plan registered 7 Dec 2026, 12:24 AM Pacific) is grade 1 of 10 in given mode. Any change may now be graded here, in either mode, if its plan has a line `Change graded: <the change>` and says why these stars suit it; the strata were drawn for restless stars and every plan reports them as the pre-registration requires.

Why this is still honest: a set is used up when people learn which stars failed and then, even without meaning to,
shape the next fix to those stars. Totals alone tell far less, so the same stars can grade several changes before
that knowledge adds up. The budget of ten is a judgement, not a proof, so there is a wear check: when a newer sealed
set exists, a release graded on both is compared, and if this set does better with 95% ranges that do not overlap,
it is retired. A mode of the set is also retired when its budget is used or when anyone opens its per-star results. A
retired mode is never graded again, and only then may its stars be studied.

What does not change: the plan registered before the run, the two modes, totals only, no tuning, every line
reported with its 95% range. No star, quota or hash changed. Rules: [docs/BLIND_TESTS.md](../../docs/BLIND_TESTS.md#reusable-grading-from-7-dec-2026).
