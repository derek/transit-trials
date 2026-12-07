# TTS-0239, Pulse second try: pre-registration, 7 Dec 2026

The first try ([TTS-0237](../../TTS-0237/README.md)) failed 4 of its 5 pass marks on a sealed set. That set is spent and was
used here as extra tuning stars, as the project's blind-test rules allow. This is a second try with a new sealed set, graded once.
The pass marks are **the same as before, unchanged** (they were written before the first try's results).

## Fresh sealed set
225 stars PT-001 to PT-225, shuffled ([`data/sealed/inputs.csv`](../data/sealed/inputs.csv)): 40 detached eclipsing binaries, 40
contact-like binaries (TESS-EB catalogue, Prsa+2022, 0.15-15 d), 25 rotation variables (Gaia DR3 `vari_rotation_modulation`), 120
quiet stars (Gaia: not flagged variable, RUWE under 1.4, no orbit, not in the variable list; dwarfs 4,500-6,500 K, Tmag 8-11.5).
Disjoint from TTS-0235's 50, the first tuning set and the first sealed set. The key is in the project files
(`/mnt/project-files/blind-test/PULSE2/sealed/answer_key.json`), never in the repository; its sha256 is
`fbaa3490f628d114ca257edd9d19be3ceab420675b85c2afd9c4af5a3efc963c` ([`data/sealed/key.sha256`](../data/sealed/key.sha256)). Nobody opened it.
Drawn with [`scripts/draw_group.py`](../scripts/draw_group.py) (one group per process).

## Bars (unchanged; all must hold; 95% Wilson ranges quoted)
| | Measure | Bar |
|---|---|---|
| B1 | Quiet stars with a repeating signal found | at most 5% (6 of 120) |
| B2 | Eclipsing binaries found | at least 80% (64 of 80) |
| B3 | Right orbital period (within 1.5%) | strict at least 65% (52 of 80) and lenient (half, one or two times) at least 80% (64 of 80) |
| B4 | Rotation variables called eclipse-like | at most 20% (5 of 25) |
Graded by [`scripts/grade.py`](../scripts/grade.py) (copy of TTS-0237's; turns each bar into a percentage of the stars measured). Not measured is
left out of the counts and listed. A fail is published as a fail; nothing is relaxed; the set is graded **once**.

## What changed since the first try (all tuned on the 370 older stars: first tuning set 185 + spent sealed set 185; none of TTS-0235's 50)
1. Chance levels per period band (smooth: up to 0.5, 2, 5 d; box: up to 0.5, 2, 6, 15 d), each the strongest peak of that band among 160
   quiet stars, leaving out a top star more than 1.5 times the next (more likely a variable).
2. Found by agreement: a smooth peak and a box peak, each at 40% of its band's level, at periods in a simple ratio (a/b up to 4, within 1.5%),
   with a fold that explains at least 30% of the variance.
3. Orbit rule: smooth variation closer than 0.5 d is two equal minima per orbit (orbit = 2 x spacing); longer smooth spacings are the orbit.
4. Reads the run of sectors (within 120 days of its first) with the most data, not just the first sector (18 of 370 stars were "not measured" before).
5. `variability.run_many(tics, workers)` runs stars side by side.
Tuning-set result (not evidence): quiet flagged 4 of 160, binaries found 148 of 160, strict period 112 of 160 (70%), lenient 139 of 160 (87%),
rotators called eclipse-like 0 of 50, 0 not measured.

## Frozen
DIPLO commit `0f1b64ab0928c22b81a1cd27614844c72f0c5031` (branch `claude/project-thread-d6ww1f`, derek/diplo draft PR 189); `calibration/variability_v1.yaml`
sha256 `f638dda73e1df885a3ff2cc1b3aa62672c1c7cd78529313489c026f84609ffed` (the first try's file, replaced before any grade of this set).
