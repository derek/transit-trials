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
