# A wide-binary gravity test in Gaia DR4: our frozen plan

Written 30 Nov 2026, before Gaia DR4 comes out (2 Dec 2026). Nobody in the project has seen DR4 data. The plan is
frozen in [`prereg_wb_v1.yaml`](prereg_wb_v1.yaml) (SHA-256 `4d9859a0…e1f3a`). This is Search 7 of the DR4 plan
(`discovery-gaia-dr4/PLAN.md` in the project files). It is not a day-one run: the code is built and rehearsed on
DR3 first, and the DR4 speeds stay hidden behind a sealed factor until that code is frozen.

## In plain words

Two stars thousands of times farther apart than the Earth and Sun still orbit each other, very slowly. At those
distances the pull between them is as weak as the pull at the edge of a galaxy, where stars move faster than the
visible mass allows. Dark matter explains that with unseen mass; MOND says gravity itself gets stronger at weak
pulls. Wide pairs of stars hold no meaningful dark matter, so they split the two ideas: Newton's gravity predicts
ordinary speeds, MOND predicts about 20% faster (a pull 1.4-1.6 times Newton's, near the Sun).

Gaia sees each pair only once, as a sideways speed difference and a separation, so the test is statistical: the
spread of speeds over thousands of pairs, compared with Newton's prediction.

## Why a frozen plan

Published analyses of the same Gaia DR3 data reach opposite answers: some find a MOND-sized boost (Chae 2023,
2024, 2025; Hernandez 2023; Yoon, Tian & Chae 2025; Chae & Yoon 2026), others find Newton (Banik et al. 2024;
Pittordis, Sutherland & Shepherd 2025; Cookson, Banik, El-Badry & Sutherland 2026; Saad & Ting 2026). The split
comes from analysis choices: how to account for hidden third stars, which pairs to keep, and how to turn sky
motions into orbits. Each was chosen after seeing the data. Our plan fixes every choice before DR4 exists, runs
both camps' choices side by side (120 variants), and states in advance which results would favour Newton, which
would favour a MOND-sized boost, and which mean "depends on the analysis".

## What is fixed

- **One number:** gamma, the measured pull divided by Newton's, for pairs where Newton's pull is below 1e-10 m/s².
  Newton predicts 1, MOND about 1.4-1.6. The dividing line is 1.20.
- **Purity ladder (new with DR4):** five ever-cleaner samples, ending with stars whose per-visit positions and
  speeds show no hidden partner. A real change in gravity should not fade as the sample gets cleaner;
  contamination should.
- **Known answers first:** fake catalogues with Newton or a 1.44 boost built in must come back right; close pairs
  (where both theories agree) must look Newtonian; the same code on DR3 must reproduce both Banik et al. 2024 and
  Chae 2023 with their settings. If not, we stop and report that.
- **Blinding:** DR4 speeds are multiplied by a secret factor until the code is frozen; one reveal.
- **Outcomes:** favours Newton, favours a MOND-sized boost, depends on the analysis, or not measured. Results
  will say "consistent with" or "favours", never "confirmed".

## Limits, stated in advance

Gaia's radial speeds (about 1 km/s at best) cannot measure the third direction of these 0.3-0.5 km/s orbits, so
this is a 2D test. MOND's prediction is used as a single boost factor, not full orbit simulations. Hidden partners
too faint and too slow for Gaia to see are handled by a population model.
