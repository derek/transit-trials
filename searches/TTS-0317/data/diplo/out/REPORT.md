# TIC 165281735: no signal to test

*Light curve built by DIPLO from TESS images, not a NASA light curve (NASA has no light curve for this star). The box is centred on the star's catalogue position; this star gives 100-100% of the light in it, and the rest was removed. Settings: `pixel_lightcurve_v1.yaml`.*

**What this means:** No repeating dip strong enough to test. Most stars look like this: either no planet passes in front of this star, or its dips are too small or too rare for TESS to show. To see how small a planet this hunt could have caught, run "diplo sensitivity TIC165281735" (planted fake planets, a few minutes). For another star worth a real hunt, run "diplo pick".

No signal: the search found no repeating dip strong enough to test in sectors 48.

![The star beside the Sun, to scale](star.svg)

*The star beside the Sun, to scale, each in the colour its surface temperature gives it.*

## The star

TIC 165281735 is a Sun-like star, about 2,405 light-years away, in the constellation Leo; 0.73 times the Sun's width, 5,331 K at the surface (the Sun: 5,772 K).

Read about it: ExoFOP https://exofop.ipac.caltech.edu/tess/target.php?id=165281735 · SIMBAD https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TIC+165281735

## For astronomers

### Other signals the search found

| Period (days) | Score (SDE) | Outcome |
| --- | --- | --- |
| 1.0733 | 4.9 | search peak (semi score), below the level worth vetting (8) |
| 1.0759 | 4.7 | search peak (semi score), below the level worth vetting (8) |
| 5.4026 | 4.4 | search peak (semi score), below the level worth vetting (8) |
| 3.1480 | 4.1 | search peak (semi score), below the level worth vetting (8) |
| 5.3912 | 3.9 | search peak (semi score), below the level worth vetting (8) |

### How this was made

DIPLO 0.20.1 (the Transit Trials toolkit), config `quick@17` (ships with DIPLO; steps: search, quick_tests, deep_tests; fingerprint ad95ce4c176c). TESS sectors used: 48 (light curve built by DIPLO from TESS images (TESScut), because NASA has no light curve for this star). Cutoffs: frozen files `periodic_gates_v11.yaml` and `deep_tests_v17.yaml` and `giant_gates_v3.yaml` and `pixel_lightcurve_v1.yaml` and `lightcurve_sources_v2.yaml`. Catalogues fetched: toi 2026-12-10T01:46:24.901245+00:00, ctoi 2026-12-10T01:46:26.882131+00:00, tce file date 2026-11-26T02:54:23Z, t16 2026-11-26T20:49:44Z, nasa_ps 2026-12-10T01:46:31.156334+00:00. Every number is in `results.json`; exact versions and file fingerprints are in `provenance.json`.

### How to credit this

Made with DIPLO 0.20.1 (Gathright, https://github.com/derek/diplo; how to cite: CITATION.cff there). Please also credit what DIPLO relies on: TESS data from MAST, Gaia (ESA), TRICERATOPS (Giacalone et al. 2021) and LEO-Vetter (Kunimoto et al. 2025).
