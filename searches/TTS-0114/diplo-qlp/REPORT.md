# TIC 358943696: Ruled out (automatic tier)

**Ruled out:** it failed Planet-sized. This tier comes from DIPLO's automatic vetting tests only. Even the best tier means a candidate, never a confirmed planet, and nothing here is "validated". A person still needs to check the points under "What a person should still check".

## The signal

| Number | Value |
| --- | --- |
| Period | 13.56258 days |
| Dip depth | 13922 ppm (1.39%) |
| Dip length | 7.79 hours |
| Dips seen | 5 |
| Search score (SDE) | 20.5 (coherent); this star's cutoff 14.9 |

![fold.png](fold.png)
![odd_even.png](odd_even.png)

## Every test

Cheapest first. "Not measured" means the data or an archive was missing; it never counts as a pass. "Info" lines are recorded but cannot change the tier.

| Test | What it checks | Outcome | Value | Cutoff | Note | Id |
| --- | --- | --- | --- | --- | --- | --- |
| Search strength | How far the dip stands above the noise of the search itself | pass | 20.49 | > 14.86 |  | `search.sde` |
| Not already known | Not a TOI/CTOI at this period or any ratio up to 10 | info | 13.56 | no period match | not in the catalogues checked | `novelty.known_object` |
| Not a NASA detection | No SPOC TCE at this period (any ratio up to 10) or dip time | info | 13.56 | no period match | not in the catalogues checked | `novelty.spoc_tce` |
| Is a dip | The folded signal goes down, not up | pass | 0.01392 | > 0 |  | `vet.depth_positive` |
| Signal-to-noise | Total transit signal over the noise | pass | 72.83 | > 7 |  | `vet.snr` |
| Odd = even | Alternate dips have the same depth (unequal = eclipsing pair at twice the period) | pass | 0.6225 | < 3 |  | `vet.odd_even` |
| No secondary eclipse | Nothing dims at half-phase | pass | -1.518 | < 3 |  | `vet.secondary` |
| Flat outside the dips | No other structure in the folded light curve | pass | 2.366 | < 3 |  | `vet.oot_chi2` |
| Not the star spinning | Period is not the star's rotation, 2x or 1/2x | pass | 6.864 | not P,2P,P/2 with power>0.05 |  | `vet.rotation_alias` |
| Not a starspot echo | Period is not 3-25x or 1/3-1/4x the star's spin | pass | 1.976 | P not n x or 1/n x spin (n 3-25, 1/n 3-4) within 0.0005 with power>0.05 |  | `vet.spot_echo` |
| Not one glitch | No single dip gives > 30% of the signal | pass | 0.2939 | < 0.3 |  | `vet.single_event` |
| Dips look alike | Median / mean single-dip depth | pass | 0.9845 | > 0.5 |  | `vet.consistency` |
| Seen every season | Each observing season detects it on its own | pass | 22.93 | each > 2 |  | `vet.season_snr` |
| Enough dips | At least 3 transits observed | pass | 5 | >= 3 |  | `vet.transit_count` |
| Planet-sized | Size from depth and star size (assuming no dilution) | fail | 20.12 | < 8 |  | `vet.size` |
| Duration fits the star | Dip length vs what this star and period predict | pass | 1.179 | between [0.25, 2.0] |  | `vet.duration` |

## What a person should still check

- Whether anyone has already written about this star (NASA Exoplanet Archive, ADS, ExoFOP).
- Each dip by eye, and whether the dips line up in time with gaps or jumps in the data.
- A sharper image of the star: TESS pixels are 21 arcseconds wide, so a faint neighbour can hide inside one.

## How this was made

DIPLO 0.1.0 (the Transit Trials toolkit). TESS sectors used: 17, 57, 84 (TESS-SPOC and SPOC light curves). Cutoffs: frozen files `periodic_gates_v7.yaml` and `deep_tests_v8.yaml`. Catalogues fetched: toi 2026-11-30T06:04:13.350886+00:00, ctoi 2026-11-30T06:04:19.378222+00:00, tce file date 2026-11-26T02:54:23Z, t16 2026-11-26T20:49:44Z, nasa_ps 2026-11-30T22:11:59.272838+00:00. Every number is in `results.json`; exact versions and file fingerprints are in `diplo_provenance.json` (renamed from DIPLO's `provenance.json`).

## How to credit this

Made with DIPLO 0.1.0 (Gathright, https://github.com/derek/diplo; how to cite: CITATION.cff there). Please also credit what DIPLO relies on: TESS data from MAST, Gaia (ESA), TRICERATOPS (Giacalone et al. 2021) and LEO-Vetter (Kunimoto et al. 2025).
