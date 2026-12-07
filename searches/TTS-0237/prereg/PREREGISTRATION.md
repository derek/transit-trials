# TTS-0237, Pulse (DIPLO's repeating-brightness detector): pre-registration, 7 Dec 2026

The bars below were written before any development-set or sealed-set result was seen. The development-stage notes at the bottom were added afterwards, before the sealed set was run, and change no bar. The detector's job: say whether a star's brightness
repeats, with what period, and whether the repeats look like eclipses. It is information only and changes no planet
verdict.

## What fails today (TTS-0235, 50 stars)
Repeating signal "found" in 22/25 known binaries and 21/25 quiet-assumed controls; right orbital period 16/25 (and
that count accepted halves, doubles and quarters).

## Stars
Development set (tuning allowed): 40 detached EBs, 40 contact-like EBs, rotation variables, 80 quiet controls (only 25 rotation variables met the filters). Sealed set (graded once): the same kind of mix (the exact counts are in grade.json; the draw is whatever the filters allow), a different seed, disjoint from the development set and from TTS-0235's 50
stars. Public inputs list shuffled ids only; the key (group and true period) lives outside the repository, its SHA-256 is
below. Draw: `scripts/draw.py` (committed with this file). Truth: EB period = TESS-EB catalogue (Prsa+2022, VizieR);
rotation period = Gaia DR3 `vari_rotation_modulation.best_rotation_period` (ESA archive; the Heidelberg copy lacks the
DR3 variability tables); quiet = Gaia DR3 not flagged variable, RUWE < 1.4, not in `vari_summary`, no two-body orbit,
not in the TESS-EB catalogue, dwarf 4500-6500 K, Tmag 8-11.5. EBs: Tmag 7-12, period 0.15-15 d. Every star has a NASA
light curve. The detector reads at most the first 6 sectors within 120 days of the first.

## What counts (fixed now)
* **Found** = the smooth-wave search or the box search is stronger than its frozen cutoff (cutoff = the strongest peak
  any of the 80 development quiet stars gave, for that search).
* **Period right (strict)** = the reported orbital period is within 1.5% of the true period.
* **Period right (lenient)** = the reported orbital period is within 1.5% of half, one or two times the true period.
* **Labelled eclipse-like** = the fold has narrow dips on a flat floor (skew below -1.0; the exact rule is frozen with
  the cutoffs).
Not measured (light curve unreadable, too little data) is left out of that count and listed; it is never "found" or
"not found".

## Bars (all four must hold on the sealed set; 95% Wilson ranges quoted for every count)
| | Measure | Bar |
|---|---|---|
| B1 | Quiet controls with a repeating signal "found" | at most 5% (4 of 80) |
| B2 | Eclipsing binaries (detached + contact) "found" | at least 80% (64 of 80) |
| B3 | Eclipsing binaries with the period right | strict at least 65% (52 of 80) and lenient at least 80% (64 of 80) |
| B4 | Rotation variables labelled eclipse-like | at most 20% (8 of 40) |
Reported with no bar: found and period right by group (detached, contact), by period band (under 0.4 d, 0.4-2 d, over
2 d) and by brightness; rotation periods; the not-measured list; every miss.

## Rules
* Everything may be tuned on the development set only. The chance cutoffs are taken from its 80 quiet stars. Then the
  settings are frozen in `calibration/variability_v1.yaml` and registered. No setting is touched after the sealed set is
  opened. The sealed set is graded **once**; a failed grade is not retried (a fix is judged on a new set).
* The step-1 stars (TTS-0235) are never used for tuning.
* If a bar fails, the result is published as a failure and the detector's tier stays "not trusted"; nothing is relaxed.
* All results are reported with misses; wording stays at "found", "labelled eclipse-like", never "confirmed".

## Development stage (added before the sealed set was run; no bar changed)
* The sealed counts are taken from the key when it is graded (`scripts/grade.py` turns each bar into a percentage of the
  stars measured: floor of 5% of quiet stars, ceiling of 80% / 65% / 80% of binaries, floor of 20% of rotators).
* Settings tuned on the development set only: the light curve is divided by a 2.5-day running median (smooth variation
  slower than about 4 days is therefore not searched); a period must fit 3 cycles; TESS's 13.7-day orbit band (12.5-14.9 d)
  cannot be a peak; a box lasts at least 3 data samples; period candidates are judged by explained variance with ties to
  the shortest; the orbit is the spacing for narrow eclipses with alike alternate dips and twice the spacing when
  alternate dips differ (5 sigma) or the variation is smooth.
* **Cutoff rule changed from "the strongest quiet star" to "the second-strongest"**: one development "quiet" star (TIC
  257723620) pulses by 1% at 0.1279 d, and Gaia had not flagged it, so a cutoff at the strongest would have been set by a
  variable. Cutoffs: smooth 16.53, box 40.96 (77 quiet stars measured).
* Development results (not evidence): binaries found 67 of 77, strict period right 52 of 77, lenient 62 of 77, quiet 1
  above each cutoff of 77 (by construction), rotators labelled eclipse-like 0 of 13 found (25 measured). Six stars not
  measured (too little data).
* DIPLO code frozen at derek/diplo commit e50a5ac0672320bef481303186a21facbea472f6; `calibration/variability_v1.yaml`
  sha256 6b89356215e6e95df69916571a3b6726c723cb15623e24fa9ceab719875a147e.

## Sealed set (drawn 7 Dec 2026, before it was run)
185 stars with ids PS-001 to PS-185 shuffled (`data/sealed/inputs.csv`); the key (group and true period) is at
`/mnt/project-files/blind-test/PULSE/sealed/answer_key.json` in the project files, never in the repository; sha256 in
`data/sealed/key.sha256`: 9b7755546725840f27fb98ae1122989ac793042a52df38c8f7be80b5e2ba14e3. The first draw found no
rotation variables (its Gaia filter was too narrow; `scripts/rot_supplement.py` added 25 from a disjoint part of the
Gaia list and reshuffled every id); nobody opened the key.
