# TTS-0301: Fragile pairs step 4, are the slow pairs' widest bins clean, and does distance explain the fast shortage?

**Result: distance does not explain the fast pairs' shortage, but the slow pairs' widest bins are not clean, so there is still no limit.** Fast and slow pairs keep their different shapes in both the near and far half of each sample. In the slow sample, 24% of the pairs between 30,000 and 100,000 AU sit in moving-group-like surroundings against 4% of the pairs under 10,000 AU. Removing them cuts the widest bin from 459 to 287 pairs, and the stars-only fit of the slow pairs alone then fails in some of the age and density variations. So the slow-only dark-object number from step 3 stays "exploratory, not a limit". Nothing here says dark matter was found.

## What this is (plain words)
Step 3 found that slow nearby pairs do not show the fast pairs' shortage of widest pairs. Two cheap checks asked whether that difference is an artefact. The plan ([PLAN.md](PLAN.md), hash in [HASHES.txt](HASHES.txt)) was written first; one prediction held (A), one did not (B).

## A. Does distance explain the fast shortage? No
Pairs between 3,000 and 100,000 AU, hidden partners dropped, split at each sample's median distance (fast 493 pc, slow 157 pc). W = pairs at 54,772-100,000 AU divided by pairs at 10,000-30,000 AU (95% exact binomial ranges, not corrected for completeness):

| Sample | Near half W | Far half W |
|---|---|---|
| Fast | 0.064 (0.051-0.080) | 0.076 (0.062-0.093) |
| Slow | 0.175 (0.151-0.202) | 0.168 (0.146-0.193) |

The halves of each sample agree, and the fast value is far below the slow one in both halves ([data/checks.json](data/checks.json)). The fast pairs' shortage is present at all distances in its sample.

## B. Are the slow pairs' widest bins inflated by moving groups? Possibly
A pair is "group-like" if its first star has at least 5 other slow-list stars within 10 pc whose sideways speed differs by at most 2 km/s.

| Separation (AU) | Pairs | Group-like | Share (95%) |
|---|---|---|---|
| 3,000-10,000 (baseline) | 7,289 | 317 | 4.3% (3.9-4.8) |
| 10,000-30,000 | 2,677 | 171 | 6.4% (5.5-7.4) |
| 30,000-100,000 | 1,208 | 293 | 24.3% (21.9-26.8) |

The widest bins are far above the baseline, so by the frozen rule they are "possibly contaminated". Caveat: the first stars of the shifted-sky false pairs are 82% group-like (237 pairs), because chance pairs form where stars are dense, so group-likeness also marks crowded places. We cannot tell here how much of the 24% is real unbound group members and how much is chance pairs in crowded fields. The control already subtracts the chance pairs (7.5% of the widest bin).

Removing the group-like pairs (false pairs scaled by 0.18 in the widest coarse bin) gives slow counts 4,182 / 2,790 / 1,582 / 924 / 628 / 287 (before: 4,368 / 2,921 / 1,678 / 999 / 749 / 459). The slow pairs alone, stars-only break-up, one starting slope, T = 5 Gyr, density 0.1: p = 0.013 (before 0.13); across the age and density variations p = 0.0 to 0.06 (before 0.0 to 0.30). The dark-object share the slow pairs alone allow becomes 1.7% to 20% (before 1.4% to 5.3%) ([data/refit_no_group_like.json](data/refit_no_group_like.json)).

## Decision by the frozen rules
The slow widest bins are not clean by this test, and the slow sample alone does not fit in every variation even before removal (T = 8 Gyr p = 0.0). So **no conditional limit is quoted**. The slow-only share from step 3 remains exploratory.

## Things to know
- The group-like test is a proxy (it cannot see groups with few members or members beyond 10 pc), and the same test was not run on the fast pairs.
- The distance halves are not corrected for completeness (the planted fakes were not split by distance).
- Per-visit position refit, real ages and an outside list of moving groups are unmeasured.
- Hunt Q-0136. Write-up by Claude (Sonnet 5.5).

## What is here
`scripts/s01_checks.py` (checks A and B), `scripts/s02_refit.py`; `data/`: checks, group-like flags per slow pair, refit.

## Suggested test improvements
- Run the group test on the fast pairs too, and against known young moving groups, so that crowding and real groups can be told apart.
- Repeat step 3's fit on the slow pairs outside known groups and clusters, with the fakes planted in the same crowding.
- Per-visit refit of the widest pairs of both samples.

Hunch: none this run.
