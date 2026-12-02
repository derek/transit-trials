# TIC 138588540: Ruled out (automatic tier, gauntlet rules)

*Made with the config `transit-trials-full@1` (fingerprint 5d8f65650b65), which does not ship with DIPLO; DIPLO's own checks have not tested it.*

**Ruled out:** it failed Flat outside the dips and Not one glitch. This tier comes from the gauntlet rules (version 1, gauntlet.yaml, fingerprint ddb39bfc2439) applied to DIPLO's automatic vetting tests only. Other rules can give another tier from the same measurements. Even the best tier means a candidate, never a confirmed planet, and nothing here is "validated". A person still needs to check the points under "What a person should still check".

## How this was made

DIPLO 0.2.0 (the Transit Trials toolkit), config `transit-trials-full@1` (not a config that ships with DIPLO; steps: search, quick_tests, deep_tests, triceratops; fingerprint 5d8f65650b65). TESS sectors used: 14, 15, 21, 41, 48, 75 (TESS-SPOC and SPOC light curves). Cutoffs: frozen files `periodic_gates_v7.yaml` and `deep_tests_v8.yaml`. Catalogues fetched: toi 2026-12-01T07:17:51.029348+00:00, ctoi 2026-12-01T07:17:52.538526+00:00, tce file date 2026-11-26T02:54:23Z, t16 2026-11-26T20:49:44Z, nasa_ps 2026-12-01T22:49:30.415886+00:00. Every number is in `results.json`; exact versions and file fingerprints are in `provenance.json`.
TESS also observed this star in sectors 74, which have no SPOC or TESS-SPOC light curve; DIPLO does not read those sectors yet.

## How to credit this

Made with DIPLO 0.2.0 (Gathright, https://github.com/derek/diplo; how to cite: CITATION.cff there). Please also credit what DIPLO relies on: TESS data from MAST, Gaia (ESA), TRICERATOPS (Giacalone et al. 2021) and LEO-Vetter (Kunimoto et al. 2025).
