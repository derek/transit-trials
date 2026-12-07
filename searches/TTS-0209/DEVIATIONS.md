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
