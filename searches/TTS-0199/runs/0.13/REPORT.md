# Fresh blind set B: DIPLO Cadence (2-minute and QLP light curves), graded once

**Result (6 Dec 2026, 9:30 PM PT):** reading NASA's 2-minute and QLP light curves gained planets and let no extra
false positive through in the headline (search) mode: 3 more of 78 confirmed planets kept (0 lost), 0 false positives
kept before and after. In the `other_lc` stratum the gain is 2 of 15 planets (sign test p = 0.5, so "a small gain on
15 planets", not more than chance). The plan's second half of mark 1 (fewer `other_lc` stars not settled) was **not
met**: 3 before, 3 after. Stars read from TESS-SPOC only did not move at all (no leak). In given mode (secondary)
10 planets were newly kept and 2 lost (p = 0.039), and 1 false positive was newly kept in `other_lc`.

Plan: [plans/plan_0.13.md](../../plans/plan_0.13.md) (registered 7 Dec 2026 00:05 UTC, before the run). Run:
Transit Trials Actions run 47721865092 (workflow `blind-b-cadence.yml`), DIPLO commit 3a3c447 (diplo #154),
`quick@10` (before) vs `quick@11` (after), same environment and download folder. Scored once per mode by
`scripts/score.py` (totals in the project folder `blind-test/FBS-B/graded/0.13-search|given/`). This was the last
planned grade on set B: the set is now spent.

## Headline: search mode (DIPLO searches each star itself)

| Group | Class | Kept before | Kept after | Not settled before | after | n | 95% range after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all | planets | 0 | 3 | 10 | 11 | 78 | 1.3-10.7% |
| all | false positives | 0 | 0 | 1 | 2 | 80 | 0-4.6% |
| other_lc | planets | 0 | 2 | 2 | 1 | 15 | 3.7-37.9% |
| other_lc | false positives | 0 | 0 | 1 | 2 | 25 | 0-13.3% |
| north_y2 | planets | 0 | 0 | 4 | 4 | 21 | 0-15.5% |
| gap_year | planets | 0 | 1 | 4 | 6 | 40 | 0.4-12.9% |
| has_2min tag | planets | 0 | 3 | 10 | 11 | 77 | 1.3-10.8% |

Flips: planets 3 newly kept, 0 lost (p = 0.25); false positives 0 and 0. Every other group and tag: no false
positive kept before or after.

## Pass marks

1. **Partly met.** `other_lc` planets kept 0 -> 2 (at least +1: met). `other_lc` not settled 3 -> 3 (should go down:
   not met). Wording for the release notes: "a small gain on 15 planets".
2. **Met.** False positives kept: `other_lc` 0 -> 0 (limit +3), whole set 0 -> 0 (limit +4).
3. **Met.** 48 stars read only TESS-SPOC curves; all 48 had bit-identical input arrays and the same call in both modes.
4. **Met in the headline mode** (0 planets lost outside `other_lc`). Given mode lost 2 (both `gap_year`) while gaining
   10; reported here, not used either way.
5. **Met in the headline mode trivially** (no false positive kept). The one false positive newly kept in given mode
   (`other_lc`) has not had TRICERATOPS yet: queued as the follow-up before release.
   **Follow-up, 7 Dec 2026: this false positive is not a Strong candidate.** TRICERATOPS, split over 4 machines
   (Actions run [47867363906](https://github.com/derek/transit-trials/actions/runs/47867363906), given mode, after
   config; one machine was lost, so 15 of the 20 repeats arrived): mean FPP 0.50 (range 0.18 to 0.87), NFPP 0, far
   from the Strong-candidate bar (FPP under 0.015 and NFPP under 0.001). Every one of the 15 repeats was above 0.18, so
   the missing 5 cannot change the answer. So the one false positive the new light curves let through the vetting tests would not become a Strong candidate. Assumes the dip is real and a typical target. Earlier
   attempts (runs 47770024269, 47830660341, 47832392552) were lost to runner problems, not to the star.
6. This file.

## Which light curves were read (after line, 158 stars)

TESS-SPOC only 48; TESS-SPOC + QLP 36; TESS-SPOC + 2-minute 35; all three 20; QLP only 9; 2-minute + QLP 9;
2-minute only 1. Before: TESS-SPOC 139, curve built from the TESS images (Mosaic) 19.

## The rotation test question (TOI-270 c)

On TOI-270 c the added 2-minute sectors made the rotation-alias test fail. On this set it did not repeat as a
pattern: the rotation test (`G1_rot`) was the first failed gate for 4 stars before and 5 after in search mode, and 3
before and 4 after in given mode, out of 158. So it is one star's behaviour, not a general effect of the new data.

## Side finding (not about this change)

In search mode DIPLO keeps very few confirmed planets on this set, before and after alike: 3 of 78 at best. The first
failed gates are mostly the size test (`G3_size`, 46 before / 62 after: the search path runs the normal size cutoff and
no giant-planet gates, so large confirmed planets fail it) and the secondary-eclipse test (`G1_sec`, 27 / 31). This is a
property of the search path's gates, worth its own look; it is reported to the coordinator.

Runtime: 13.9 CPU-hours over 8 shards (longest star 68 minutes); about 4.5 hours wall time.
Raw files (blind ids only): project folder `blind-test/FBS-B/runs/0.13/`.
