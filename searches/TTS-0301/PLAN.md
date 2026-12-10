# TTS-0301 Fragile pairs, step 4: cheap checks (frozen plan, 10 Dec 2026, before either check was run)

Q-0136. Derek chose the cheap checks on a decision card on 10 Dec 2026 (5:31 PM Pacific). Follows TTS-0299 (PR 787, step 3).
Uses only data already downloaded in TTS-0286 / TTS-0291 / TTS-0299 (pair lists, hidden-partner ids) plus the slow star list of TTS-0299.
The slow pairs' counts by bin were seen in step 3; nothing below was computed yet.

## Check A: does distance explain the fast pairs' shortage?
For each sample (fast TTS-0286 DR4 pairs; slow TTS-0299 pairs), hidden partners dropped, separation 3e3 to 1e5 AU, split the pairs at the median
pair distance (1000/plx) into a near half and a far half. For each half report the widest-bin share W = pairs in 54,772-100,000 AU divided by pairs in
10,000-30,000 AU, with exact binomial 95% ranges. Not corrected for completeness (completeness per half is unknown, the fakes were not split by distance).
Prediction: W for fast pairs is below W for slow pairs in both halves; the near and far halves of one sample have W within each other's 95% ranges.
Rule: if W differs between a sample's halves by more than their combined 95% ranges, distance (completeness, contamination) can shape the widest bin and
the step-2 shortage is not trusted until the fakes are re-run by distance.

## Check B: are the slow pairs' widest bins inflated by unbound moving-group members?
"Group-like" pair: its first star has at least 5 other stars of the slow star list (after the star cuts) inside 10 pc in 3-D (ra, dec, 1000/plx) whose
tangential velocity differs from the star's by at most 2 km/s (computed at the star's distance from the proper-motion difference). Fraction of group-like
pairs in the widest bin (30,000-100,000 AU) versus the baseline bin 3,000-10,000 AU (mostly ordinary binaries), exact 95% ranges.
The same statistic is also given for the shifted-sky false pairs' first stars as a chance reference (offset (+1 degree, 0)).
Rule: the widest bins are called "possibly contaminated" if the group-like share there exceeds the baseline's 95% upper edge. In that case the group-like
pairs are removed and slow-alone refitted (stars-only single slope, T = 5 Gyr, rho_star = 0.1, and the T and density variations of TTS-0299) and the
dark-object share it allows is recomputed as in TTS-0299 (exploratory), reported next to the unremoved value.
If the widest bins are not above baseline, they are called "clean by this test". Only then may the slow-alone dark-object share be quoted as a
conditional limit, and only if the slow sample alone fits stars-only break-up (p >= 0.05) in every variation of TTS-0299; with the wording "conditional on the
break-up model, one starting slope and the environment, not a limit on all dark objects". Otherwise no limit.
The group test is a proxy: it cannot see groups with few members in the sample, or members beyond 10 pc.

## Not done / unmeasured, said in advance
Per-visit position refit; real ages; any non-Gaia group membership list. Results PR only; no scheduled jobs.
