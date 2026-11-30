# Blind test of the vetting pipeline: results

**Result: the pipeline did NOT pass the pre-registered blind test** (C1 MISS, C2 pass).

- Real planets kept (Vetted or Strong candidate): 2 of 20 (10%; 95% range 3%-30%)
- False positives kept by mistake: 0 of 20 (0%; 95% range 0%-16%) (under 15%)
- False positives ruled out: 20 of 20 (100%; 95% range 84%-100%)
- False positives that reached Strong candidate: 0

| # | Criterion | Result | Pass mark | |
| --- | --- | --- | --- | --- |
| C1 | planets kept minus false positives kept | +10% (95% range -8% to +30%) | range above 0 | MISS |
| C2 | false positives at Strong candidate | 0 of 20 | 0 | pass |
| C3 | planets among everything kept | 100% (95% range 34%-100%) | at least 75% | pass |
| C4 | planets kept | 2 of 20 (10%; 95% range 3%-30%) | at least 70% | MISS |
| C5 | false positives ruled out | 20 of 20 (100%; 95% range 84%-100%) | at least 50% | pass |

## Calls by group

| | Strong candidate | Vetted | Not settled | Ruled out |
| --- | --- | --- | --- | --- |
| Real planets | 0 | 2 | 4 | 14 |
| False positives | 0 | 0 | 0 | 20 |

## With the Gaia rule-out tests switched off

The held-out half had been used once before by Gaia tests only (see the pre-registration).

Planets kept 2 of 20 (10%; 95% range 3%-30%); false positives kept 1 of 20 (5%; 95% range 1%-24%); ruled out 19 of 20 (95%; 95% range 76%-99%). C1 MISS, C2 pass.

## Two more ways, from prereg/DEVIATIONS.md

- As literally pre-registered (small-planet gates for every size, so every giant fails its size gate): planets kept 0 of 20 (0%; 95% range 0%-16%) (under 15%), false positives kept 0 of 20 (0%; 95% range 0%-16%) (under 15%); C1 MISS, C2 pass.
- Without TIC 361343239 (it was also in the giant-gate answer key): planets kept 2 of 19 (11%; 95% range 3%-31%), false positives kept 0 of 20 (0%; 95% range 0%-16%) (under 15%); C1 MISS, C2 pass.

## False positives by kind

| Kind | n | ruled out | kept |
| --- | --- | --- | --- |
| fp_unspecified | 10 | 10 | 0 |
| off_target | 7 | 7 | 0 |
| on_target_or_eb | 3 | 3 | 0 |

Blind search found the signal above its cutoff (information only): planets 18 of 20, false positives 18 of 20.

## Every star

FPP: TRICERATOPS mean of 20 runs; assumes the dip is real and a typical target.

| Blind id | TIC | TOI | Truth | Kind | Gates | Our call | Why | FPP (range) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BT-01 | 257052211 | 7350.01 | FP | fp_unspecified | giant_gates_v1 | ruled_out | cheap gate: G1_sec, G1_seasons |  |
| BT-02 | 350020859 | 5141.01 | KP | planet | periodic_gates_v6 | ruled_out | cheap gate: G1_seasons |  |
| BT-03 | 374400599 | 1582.01 | FP | off_target | giant_gates_v1 | ruled_out | fit rho 0.02, star rho 0.33 (solar), b 1.14; shape fits a V or a large body better (large-k dchi2 -10.0, V-minus-flat 25 |  |
| BT-04 | 281196902 | 3755.01 | CP | planet | giant_gates_v1 | ruled_out | FA=False FP=True |  |
| BT-05 | 247873937 | 4738.01 | FP | fp_unspecified | giant_gates_v1 | ruled_out | cheap gate: G1_oot |  |
| BT-06 | 283621618 | 5806.01 | CP | planet | giant_gates_v1 | ruled_out | cheap gate: G1_oot |  |
| BT-07 | 293567206 | 2173.01 | FP | off_target | periodic_gates_v6 | ruled_out | cheap gate: G1_sec, G1_oot |  |
| BT-08 | 167009792 | 1941.01 | FP | off_target | periodic_gates_v6 | ruled_out | FA=False FP=True |  |
| BT-09 | 365389353 | 1390.01 | FP | fp_unspecified | giant_gates_v1 | ruled_out | cheap gate: G1_sec, G1_oot |  |
| BT-10 | 410528770 | 1502.01 | FP | fp_unspecified | giant_gates_v1 | ruled_out | fit rho 0.38, star rho 0.09 (solar), b 0.18; dip is on Gaia DR3 2203579361166171776 (G=14.4, 31.4" away), not the target |  |
| BT-11 | 423275733 | 578.01 | KP | planet | giant_gates_v1 | not_settled | unmeasured: not measured: shape.radius_ratio | 0.745 (0.61-0.84) |
| BT-12 | 151724385 | 5795.01 | CP | planet | periodic_gates_v6 | ruled_out | cheap gate: G1_oot |  |
| BT-13 | 88114177 | 5531.01 | CP | planet | periodic_gates_v6 | not_settled | unmeasured: not measured: shape.radius_ratio, pixel.host | 0.0386 (0.033-0.042) |
| BT-14 | 287190564 | 1309.01 | FP | fp_unspecified | giant_gates_v1 | ruled_out | cheap gate: G1_oot |  |
| BT-15 | 260298958 | 2205.01 | FP | fp_unspecified | giant_gates_v1 | ruled_out | cheap gate: G1_sec, G1_oot, G1_rot |  |
| BT-16 | 220016044 | 357.01 | FP | fp_unspecified | periodic_gates_v6 | ruled_out | FA=True FP=False; Ruled out by Gaia: epoch scatter 33.89 km/s vs cut 8.4157 |  |
| BT-17 | 231076038 | 2618.01 | FP | off_target | periodic_gates_v6 | ruled_out | cheap gate: G1_sec |  |
| BT-18 | 16187321 | 3542.01 | FP | on_target_or_eb | giant_gates_v1 | ruled_out | Ruled out by Gaia: non_single_star = 2 (SB1); Gaia orbit period 4.206 d matches the transit period 4.202 d, K = 13.1 km/ |  |
| BT-19 | 290131778 | 123.01 | CP | planet | giant_gates_v1 | ruled_out | cheap gate: G1_sec, G1_oot |  |
| BT-20 | 229510866 | 1181.01 | CP | planet | giant_gates_v1 | ruled_out | cheap gate: G1_sec, G1_oot |  |
| BT-21 | 243014114 | 4512.01 | KP | planet | periodic_gates_v6 | ruled_out | cheap gate: G1_rot, G1_single |  |
| BT-22 | 239372503 | 4502.01 | FP | off_target | periodic_gates_v6 | ruled_out | cheap gate: G1_oe, G1_oot |  |
| BT-23 | 4646810 | 461.01 | CP | planet | periodic_gates_v6 | ruled_out | cheap gate: G1_single |  |
| BT-24 | 71854732 | 3658.01 | FP | on_target_or_eb | periodic_gates_v6 | ruled_out | cheap gate: G1_sec, G1_oot, G1_seasons |  |
| BT-25 | 31858843 | 1069.01 | KP | planet | giant_gates_v1 | ruled_out | FA=False FP=True |  |
| BT-26 | 44792534 | 954.01 | CP | planet | giant_gates_v1 | ruled_out | cheap gate: G1_oot |  |
| BT-27 | 7624182 | 412.01 | FP | fp_unspecified | periodic_gates_v6 | ruled_out | cheap gate: G1_sec, G1_oot |  |
| BT-28 | 14614418 | 750.01 | KP | planet | giant_gates_v1 | vetted | FPP 0.36 | 0.36 (0.29-0.47) |
| BT-29 | 394287035 | 2328.01 | CP | planet | giant_gates_v1 | vetted | FPP 0.0459 | 0.0459 (4.3e-05-0.15) |
| BT-30 | 118301361 | 1604.01 | FP | fp_unspecified | giant_gates_v1 | ruled_out | fit rho 0.23, star rho 0.08 (solar), b 0.28; shape fits a V or a large body better (large-k dchi2 -25.9, V-minus-flat 4. |  |
| BT-31 | 75427473 | 5119.01 | FP | off_target | periodic_gates_v6 | ruled_out | cheap gate: G1_oot |  |
| BT-32 | 310483807 | 1040.01 | FP | off_target | periodic_gates_v6 | ruled_out | cheap gate: G1_snr, G4_dur |  |
| BT-33 | 331691841 | 5947.01 | CP | planet | periodic_gates_v6 | ruled_out | cheap gate: G1_oot, G1_seasons, G2_ntr |  |
| BT-34 | 405484221 | 4636.01 | FP | on_target_or_eb | periodic_gates_v6 | ruled_out | cheap gate: G1_single, G1_seasons |  |
| BT-35 | 132320310 | 3436.01 | FP | fp_unspecified | giant_gates_v1 | ruled_out | cheap gate: G1_oot |  |
| BT-36 | 55092869 | 664.01 | KP | planet | giant_gates_v1 | ruled_out | cheap gate: G1_oot |  |
| BT-37 | 67512645 | 6894.01 | CP | planet | giant_gates_v1 | not_settled | unmeasured: not measured: shape.radius_ratio |  |
| BT-38 | 361343239 | 2977.01 | CP | planet | periodic_gates_v6 | ruled_out | cheap gate: G1_seasons |  |
| BT-39 | 122612091 | 264.01 | KP | planet | giant_gates_v1 | ruled_out | cheap gate: G1_sec, G1_oot |  |
| BT-40 | 224297258 | 1279.01 | CP | planet | periodic_gates_v6 | not_settled | unmeasured: not measured: shape.radius_ratio |  |

Source: `/mnt/project-files/blind-test/TTS-0057/run/stars/*.json + /mnt/project-files/blind-test/TTS-0057/sealed/answer_key.json`; numbers in `data/numbers.json`, written by `scripts/score.py`.
