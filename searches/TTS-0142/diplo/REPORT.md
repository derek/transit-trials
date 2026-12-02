# TIC 150299840: a dip every 19.4722 days, measured

**Measured:** 11 tests within their cutoffs, 2 outside (Flat outside the dips and Planet-sized). This report says what DIPLO measured and which frozen cutoff each test was compared with; it gives no verdict. A dip that stays within every cutoff is still only a signal, never a confirmed planet. To also get a tier, run again with a config that names a rule file (`rules:` in the config; the Transit Trials project's rules are rules/gauntlet.yaml in its repository).

Not a new find: the TOI and CTOI lists and NASA's 2-minute detection list (SPOC TCEs) already hold a signal at this period (or a simple multiple of it).

## The signal

| Number | Value |
| --- | --- |
| Period | 19.47219 days |
| Dip depth | 5036 ppm (0.504%) |
| Dip length | 6.41 hours |
| Dips seen | 38 |
| Search score (SDE) | 37.8 (coherent); this star's cutoff 14.9 |

![fold.png](fold.png)
![odd_even.png](odd_even.png)

## Every test

Cheapest first. Each value is compared with its frozen cutoff. "Not measured" means the data or an archive was missing; it is never treated as within the cutoff. "Info" lines are recorded with no cutoff.

| Test | What it checks | Outcome | Value | Cutoff | Note | Id |
| --- | --- | --- | --- | --- | --- | --- |
| Search strength | How far the dip stands above the noise of the search itself | within the cutoff | 37.82 | > 14.86 |  | `search.sde` |
| Not already known | Not a TOI/CTOI at this period or any ratio up to 10 | info | 19.47 | no period match | already known: matches a catalogued signal | `novelty.known_object` |
| Not a NASA detection | No SPOC TCE at this period (any ratio up to 10) or dip time | info | 19.47 | no period match | already known: matches a catalogued signal | `novelty.spoc_tce` |
| Is a dip | The folded signal goes down, not up | within the cutoff | 0.005036 | > 0 |  | `vet.depth_positive` |
| Signal-to-noise | Total transit signal over the noise | within the cutoff | 152.7 | > 7 |  | `vet.snr` |
| Odd = even | Alternate dips have the same depth (unequal = eclipsing pair at twice the period) | within the cutoff | 0.6773 | < 3 |  | `vet.odd_even` |
| No secondary eclipse | Nothing dims at half-phase | within the cutoff | -0.1461 | < 3 |  | `vet.secondary` |
| Flat outside the dips | No other structure in the folded light curve | outside the cutoff | 23.41 | < 3, or red-noise version < 3 and leftovers < 3% of the dip |  | `vet.oot_chi2` |
| Not the star spinning | Period is not the star's rotation, 2x or 1/2x | within the cutoff | 0.7957 | not P,2P,P/2 with power>0.05 |  | `vet.rotation_alias` |
| Not a starspot echo | Period is not 3-25x or 1/3-1/4x the star's spin | within the cutoff | 24.47 | P not n x or 1/n x spin (n 3-25, 1/n 3-4) within 0.0005 with power>0.05 |  | `vet.spot_echo` |
| Not one glitch | No single dip gives > 30% of the signal | within the cutoff | 0.08332 | < 0.3 |  | `vet.single_event` |
| Dips look alike | Median / mean single-dip depth | within the cutoff | 1.029 | > 0.5 |  | `vet.consistency` |
| Seen every season | Each observing season detects it on its own | within the cutoff | 73.72 | each > 2 |  | `vet.season_snr` |
| Enough dips | At least 3 transits observed | within the cutoff | 38 | >= 3 |  | `vet.transit_count` |
| Planet-sized | Size from depth and star size (assuming no dilution) | outside the cutoff | 15.23 | < 8 |  | `vet.size` |
| Duration fits the star | Dip length vs what this star and period predict | within the cutoff | 0.7587 | between [0.25, 2.0] |  | `vet.duration` |

## What a person should still check

- Whether anyone has already written about this star (NASA Exoplanet Archive, ADS, ExoFOP).
- Each dip by eye, and whether the dips line up in time with gaps or jumps in the data.
- A sharper image of the star: TESS pixels are 21 arcseconds wide, so a faint neighbour can hide inside one.

## How this was made

DIPLO 0.2.0 (the Transit Trials toolkit), config `full@1` (ships with DIPLO; steps: search, quick_tests, deep_tests, triceratops; fingerprint 5c2349839889). TESS sectors used: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 28, 29, 30, 31, 32, 33, 34, 35, 36, 38, 39, 61, 62, 63, 64, 65, 66, 67, 68, 69 (TESS-SPOC and SPOC light curves). Cutoffs: frozen files `periodic_gates_v7.yaml` and `deep_tests_v8.yaml`. Catalogues fetched: toi 2026-12-01T07:17:51.029348+00:00, ctoi 2026-12-01T07:17:52.538526+00:00, tce file date 2026-11-26T02:54:23Z, t16 2026-11-26T20:49:44Z, nasa_ps 2026-12-01T22:49:30.415886+00:00. Every number is in `results.json`; exact versions and file fingerprints are in `provenance.json`.
TESS also observed this star in sectors 87, 88, 89, 90, 93, 94, 95, 96, 97, 98, which have no SPOC or TESS-SPOC light curve; DIPLO does not read those sectors yet.

## How to credit this

Made with DIPLO 0.2.0 (Gathright, https://github.com/derek/diplo; how to cite: CITATION.cff there). Please also credit what DIPLO relies on: TESS data from MAST, Gaia (ESA), TRICERATOPS (Giacalone et al. 2021) and LEO-Vetter (Kunimoto et al. 2025).
