# TTS-0243: weighing TESS giant-planet candidates with Gaia: which ones are really stars?

**Result: of 4,022 giant-sized TESS candidates (bigger than 8 Earth radii, not already marked false positive), 50 have a Gaia orbit with the same period as the TESS dips, and for 46 of those Gaia's wobble implies a companion above 80 Jupiter masses, which is a star, not a planet.** Two more (TOI-2119.01 and TOI-5575.01) come out at 64 to 76 Jupiter masses (brown-dwarf size), and 2 could not be measured. Both brown-dwarf-size rows are published brown dwarfs, which is a check that the weighing works: TOI-2119 b is a transiting brown dwarf ([Canas+ 2022](https://arxiv.org/abs/2202.08842)) and TOI-5575 b is a 72.4 +- 4.1 Jupiter-mass brown dwarf ([Gan+ 2025](https://arxiv.org/abs/2507.09461)), against Gaia's lower bounds of 76 and 64. ExoFOP still lists TOI-2119.01 as "confirmed planet". None of the 50 has a Gaia mass under 13 Jupiter masses. Run 8 Dec 2026, Pacific. Gaia source: ESA TAP (`gea.esac.esa.int`, answered; Heidelberg not needed). TOI list: the ExoFOP copy saved 7 Dec in the shared cache.

## Why this check
A star's wobble at the same period as the dips is a direct weighing of the object that crosses it. A planet of Jupiter's mass leaves a wobble too small for Gaia at periods of days to months; a star leaves a big one. So if Gaia sees a wobble at the dip period, the object is heavy.

## Method ([s01_match.sh](scripts/s01_match.sh), [s02_mass.py](scripts/s02_mass.py))
1. ExoFOP TOIs with a planet radius over 8 Earth radii whose TESS disposition is not FP or FA (4,022 of 6,763).
2. Cross-match by position (within 3 arcseconds) with Gaia DR4's two-body orbit table: 233 of them have some Gaia orbit.
3. Keep Gaia orbits whose period is within 2% of the TOI period (50 TOIs). The other orbits (183 TOIs) are a different, usually wide, companion, not the dip-maker (example: TOI-182.01, dips every 1.77 days, Gaia orbit 1,195 days).
4. Companion mass from Gaia's orbit size, parallax and period, with the star's mass from the TOI list (surface gravity and radius), treating the companion as dark. This is a **lower bound**: a companion that gives off light would need to be heavier to make the same wobble.

## What we do not know
- The star's mass comes from catalogue values and is rough (a 20% error moves the mass by about 15%). The 80 and 13 Jupiter-mass lines are not crossed by an error that small for most rows, but 2119.01 (76) and 5575.01 (64) sit close to or inside the brown-dwarf band either way.
- Gaia fits an orbit at the TOI period for stars that are eclipsing binaries with the dips in the TESS data; that is the point, but a Gaia orbit can also be an artefact of the dips-induced brightness changes. Rows with Gaia speeds (`AstroSpectroSB1/SB2`, 20 of 50) are the firmest.
- Only dips at the same period were weighed. Giants with no Gaia orbit (3,789 of 4,022) are not weighed at all: Gaia's silence is not a pass.
- I read the literature only for the two brown-dwarf-size rows (above); the other 48 were not read. Nothing here was sent outside the project.

## Step 2: does Gaia's RUWE separate stars from planets when there is no Gaia orbit? (rule: [RULE_STEP2_WRITTEN_FIRST.md](RULE_STEP2_WRITTEN_FIRST.md))
**Result: partly. A RUWE above 1.12 is about 5 times as common among impostors (24%, 95% range 21-28%) as among confirmed or known giant planets (5%, 3.6-6.9%, by construction), so it passes the pre-written bar and may be used as a label that only lowers a tier. It catches under a quarter of impostors, so it is a weak extra, not a test.** RUWE is how badly Gaia's single-star position fit fails; a hidden heavy companion makes it jump. Source: ESA TAP cone look-ups (`gea.esac.esa.int`, answered), the source in 5 arcsec whose G magnitude is closest to the TESS magnitude ([s03_ruwe.py](scripts/s03_ruwe.py), [s03b_ruwe_fp.py](scripts/s03b_ruwe_fp.py), [s04_grade_ruwe.py](scripts/s04_grade_ruwe.py), [ruwe_grade.csv](ruwe_grade.csv)).
- Planets: 678 KP/CP giants with a RUWE. Cutoff (95% of them below): 1.122, set from planets only.
- Impostors: 553 FP giants (24%, 132 above) and 17 of the 46 heavy rows of step 1 that have a RUWE (29%, 5 above; the rest have no RUWE in DR4, as stars with an orbit solution often do, so "not measured").
- Open candidates (PC/APC, 2,815 with a RUWE): 516 (18%, 17-20%) are above 1.122, which is about 3.5 times the planet rate: these are the ones the label would mark "heavy-looking wobble" (not a ruling out).
- Cross-match could pick a neighbour at the wrong G; 2 of 4,022 TOIs had no Gaia source.
- Not tested: whether RUWE adds anything once the standard DIPLO tests have already run (needs the deep scorecard); that is the next step if this goes into DIPLO.

## Tiers
No Transit Trials case changes. Every one of the 50 is a TESS candidate that Gaia says is probably a binary star.

Files: [results.csv](results.csv) (one row per TOI, best Gaia solution), `data/toi_x_orbits.csv` (all matches), `data/toi_upload.csv` (the TOIs matched).

## Suggested test improvements
1. Add "Gaia orbit at the dip period, implied mass" as a labelled vetting row for every TESS candidate, in DIPLO's vetting step (cheap: one cross-match).
2. For giants with a Gaia orbit at the dip period but no mass, use Gaia's own `nss_masses` table if available.
