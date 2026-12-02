# TIC 310231275: no signal to test

*Made with the config `transit-trials-full@1` (fingerprint 5d8f65650b65), which does not ship with DIPLO; DIPLO's own checks have not tested it.*

Not found: the search does not find a repeating dip within 1% of 0.8294 days in the TESS light curves it could fetch (sectors 24, 25, 51), so there is nothing to test. That is not evidence against the signal: with few sectors a long-period signal may show only one or two dips, and stars with light curves only from other pipelines (QLP) are not covered yet. The strongest signals the search did find are listed below.

## Other signals the search found

| Period (days) | Score (SDE) | Outcome |
| --- | --- | --- |
| 18.2184 | 8.4 | not the period asked for |
| 1.5841 | 8.2 | not the period asked for |

## How this was made

DIPLO 0.2.0 (the Transit Trials toolkit), config `transit-trials-full@1` (not a config that ships with DIPLO; steps: search, quick_tests, deep_tests, triceratops; fingerprint 5d8f65650b65). TESS sectors used: 24, 25, 51 (TESS-SPOC and SPOC light curves). Cutoffs: frozen files `periodic_gates_v7.yaml` and `deep_tests_v8.yaml`. Catalogues fetched: toi 2026-12-01T07:17:51.029348+00:00, ctoi 2026-12-01T07:17:52.538526+00:00, tce file date 2026-11-26T02:54:23Z, t16 2026-11-26T20:49:44Z, nasa_ps 2026-12-01T22:49:30.415886+00:00. Every number is in `results.json`; exact versions and file fingerprints are in `provenance.json`.

## How to credit this

Made with DIPLO 0.2.0 (Gathright, https://github.com/derek/diplo; how to cite: CITATION.cff there). Please also credit what DIPLO relies on: TESS data from MAST, Gaia (ESA), TRICERATOPS (Giacalone et al. 2021) and LEO-Vetter (Kunimoto et al. 2025).
