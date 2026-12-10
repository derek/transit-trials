# TTS-0308: Is the "11.6 Jupiter wobble" on Gaia DR4 6101113885650403968 really a red dwarf? (H-184003)

**Result: did not hold up. No glowing red dwarf of 0.08 Suns or more can reproduce this star's wobble while staying 5 magnitudes fainter than the star. A hidden companion that heavy would have to be nearly as bright as the star itself, and the star would then look like an obvious pair.** Run 10 Dec 2026, about 30 minutes, no light curves involved (arithmetic on Gaia's orbit row), `claude-sonnet-5-5`. This test does not use DIPLO's search, so no DIPLO version applies.

## Idea and prediction (written before the run)
Gaia's fit assumes the companion is dark. A lit companion pulls the star's light centre less, so the same wobble needs a heavier companion. Prediction: a companion of at least 0.08 Suns reproduces the wobble within 2 sigma and would be at least 5 magnitudes fainter than the star in Gaia's G band (HELD UP IF rule, H-184003). Unmeasured if the host's mass or the orbit row could not be read.

## Inputs (and where they came from)
- Orbit row, `searches/TTS-0241/data/orbits.csv` (Gaia DR4 two-body orbit, solution "Orbital"): period 1,610.8 days, wobble size a0 = 0.594 milliarcseconds, parallax 16.38 mas, significance 12.2 (1-sigma on a0 taken as a0 / 12.2, a rough value).
- Star: G 11.89, BP-RP 2.02, parallax 16.43 mas (ESA Gaia TAP, DR3 `gaia_source`; the ESA copy answered; Heidelberg was not needed). Its RUWE is 1.69, which is high for a single star.
- **Host mass: not measured by Gaia.** DR3 `astrophysical_parameters` has no mass for this star and ESA's TAP has no DR4 astrophysical table. I took the star's absolute brightness (M_G 7.96) and read its mass off a small approximate main-sequence table typed into `scripts/lit_companion.py` (about 0.59 Suns), and tried 0.45 and 0.75 Suns as well. The table is approximate, not Mamajek's published one.

## Numbers (`data/result.txt`, script `scripts/lit_companion.py`)
- If the companion were dark (Gaia's assumption): 8.5 to 12.0 Jupiter masses for hosts of 0.45 to 0.75 Suns (10.2 at 0.59).
- A lit red dwarf of exactly 0.08 Suns would produce a wobble of about 5.4 mas, nine times the 0.59 mas seen. Every mass from 0.08 to about 0.5 Suns gives 2.6 to 14 mas (host 0.45 Suns), far too large. A lit companion's pull is smaller than a dark one's only as its light approaches the host's.
- The only mass where a lit companion matches a0 is about 0.55 to 0.59 Suns, a near twin only 0.07 to 0.4 magnitudes fainter than the star, not 5.
- So the rule's two conditions never hold together for any host mass tried. Because the 0.08-Sun answer is nine times too big, the verdict does not depend on the rough table.

## Hunch
Hunch, not a finding: the near-twin match is worth a thought. The star is about 1 magnitude brighter than a lone star of its colour would be if the table is right, and its RUWE is 1.69, so it could be an unresolved pair of similar stars; a pair would also explain a small wobble. This is unmeasured: the table is rough and a tight pair would show in the spectrum or in TESS eclipses. Test: check TESS and RV data for this star (RV is in `searches/TTS-0241/data/gaia_source_rv.csv`: 34 transits, no variability flag).

## Hunch follow-up
H-184003 (raised in the Gaia DR4 scouting): **did not hold up.** See numbers above. Note: the 11.6 Jupiter wobble is still a lead, not a planet; this test only removes one way it could be a faint red dwarf.

## Suggested test improvements
none.
