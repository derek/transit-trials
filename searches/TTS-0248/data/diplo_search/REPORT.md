# TIC 106734003: a dip every 8.1434 days, measured

*Light curve built by DIPLO from TESS images, not a NASA light curve (NASA has no light curve for this star). The box is centred on the star's catalogue position; this star gives 95-97% of the light in it, and the rest was removed. Settings: `pixel_lightcurve_v1.yaml`.*

**What this means:** The star dims by about 0.71% for 3.9 hours every 8.14 days. It is not stronger than what noise alone makes on this star, so it may well be noise. It fails 1 test (Flat outside the dips), which usually means something other than a planet makes it, such as a pair of stars eclipsing each other. The tests are strict and can also turn away a real planet; the report says what each one measured. It matches a signal already known (the TOI list or NASA's detection lists): a re-find, not a new find, which shows the hunt works. For a new find, try a star with no known planet. The search also found 2 weaker signals; see "Other signals the search found" in the report. To see how small a planet this hunt could have caught, run "diplo missed TIC106734003" (planted fake planets, a few minutes).

**Measured:** 13 tests within their cutoffs, 1 outside (Flat outside the dips). This report says what DIPLO measured and which frozen cutoff each test was compared with; it gives no verdict. A dip that stays within every cutoff is still only a signal, never a confirmed planet. To also get a tier, run again with a config that names a rule file (`rules:` in the config; the Transit Trials project's rules are rules/gauntlet.yaml in its repository).

**Below the chance level:** its search score (13.3) is not above this star's chance level (14.9, from the same search on the light curve turned upside down). Noise alone makes signals this strong, so the tests below say little about it, whether they pass or not.

## The star

TIC 106734003 is a Sun-like star, about 1,689 light-years away, in the constellation Vela; 1.17 times the Sun's width, 5,968 K at the surface (the Sun: 5,772 K).

Read about it: ExoFOP https://exofop.ipac.caltech.edu/tess/target.php?id=106734003 · SIMBAD https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TIC+106734003

Not a new find: the TOI and CTOI lists already holds a signal at this period (or a simple multiple of it).

## What it looks like

![lightcurve.png](lightcurve.png)

Top: every brightness measurement TESS took of this star, before DIPLO flattens the light curve; the orange ticks show where each dip should fall, and the orange points fall during a dip. Bottom: a zoom on a few orbits, drawn at the same scale for every star, so a restless star and a quiet one look different at a glance.

![fold.png](fold.png)

All the dips stacked on top of each other (folded on the period). A planet gives a flat-bottomed or rounded dip that is the same every time; the orange line is the average.

![odd_even.png](odd_even.png)

Odd-numbered dips beside even-numbered dips. If they differ in depth, the dips are probably two stars eclipsing each other, not one planet.

## The signal in plain words

- **How often:** a dip every 8.14 days.
- **How deep:** the star gets 0.71% dimmer (about 1 part in 141).
- **How long:** each dip lasts about 3.9 hours.
- **How many seen:** 21 dips in the TESS data.

The numbers behind the pictures are in `lightcurve.csv` and `dip.csv`, ready for an interactive chart.

## What a person should still check

- Whether anyone has already written about this star (NASA Exoplanet Archive, ADS, ExoFOP).
- Each dip by eye, and whether the dips line up in time with gaps or jumps in the data.
- A sharper image of the star: TESS pixels are 21 arcseconds wide, so a faint neighbour can hide inside one.

## For astronomers

Every number, cutoff and test below is also in `results.json`; ask about any of them.

### The signal

| Number | Value |
| --- | --- |
| Period | 8.14344 days |
| Dip depth | 7101 ppm (0.71%) |
| Dip length | 3.87 hours |
| Dips seen | 21 |
| Search score (SDE) | 13.3 (coherent); this star's cutoff 14.9 |

### Every test

Cheapest first. Each value is compared with its frozen cutoff. "Not measured" means the data or an archive was missing; it is never treated as within the cutoff. "Info" lines are recorded with no cutoff.

| Test | What it checks | Outcome | Value | Cutoff | Note | Id |
| --- | --- | --- | --- | --- | --- | --- |
| Search strength | How far the dip stands above the noise of the search itself | outside the cutoff | 13.3 | > 14.86 |  | `search.sde` |
| Not already known | Not a TOI/CTOI at this period or any ratio up to 10 | info | 8.143 | no period match | already known: matches a catalogued signal | `novelty.known_object` |
| Not in NASA's 2-minute detection list | No SPOC TCE at this period (any ratio up to 10) or dip time. This list covers 2-minute targets only; NASA's full-frame search is the separate 'NASA full-frame detection list' row | info | 8.143 | no period match | not in the catalogues checked | `novelty.spoc_tce` |
| Is a dip | The folded signal goes down, not up | within the cutoff | 0.007101 | > 0 |  | `vet.depth_positive` |
| Signal-to-noise | Total transit signal over the noise | within the cutoff | 48.43 | > 7 |  | `vet.snr` |
| Odd = even | Alternate dips have the same depth (unequal = eclipsing pair at twice the period) | within the cutoff | 0.707 | < 3 |  | `vet.odd_even` |
| No secondary eclipse | Nothing dims at half-phase | within the cutoff | -0.3836 | < 3 |  | `vet.secondary` |
| Flat outside the dips | No other structure in the folded light curve | outside the cutoff | 5.398 | < 3, or red-noise version < 3 and leftovers < 3% of the dip |  | `vet.oot_chi2` |
| Not the star spinning | Period is not the star's rotation, 2x or 1/2x | within the cutoff | 13.81 | not P,2P,P/2 with power>0.05 |  | `vet.rotation_alias` |
| Not a starspot echo | Period is not 3-25x or 1/3-1/4x the star's spin | within the cutoff | 0.5896 | P not n x or 1/n x spin (n 3-25, 1/n 3-4) within 0.0005 with power>0.05 |  | `vet.spot_echo` |
| G1_mirror |  | within the cutoff | 1.791 | other way up < 7.0 or < 0.5 x own strength |  | `G1_mirror` |
| Not one glitch | No single dip gives > 30% of the signal | within the cutoff | 0.09221 | < 0.3 |  | `vet.single_event` |
| Dips look alike | Median / mean single-dip depth | within the cutoff | 0.9674 | > 0.5 |  | `vet.consistency` |
| Seen every season | Each observing season detects it on its own | within the cutoff | 20.07 | each > 2 |  | `vet.season_snr` |
| Enough dips | At least 3 transits observed | within the cutoff | 21 | >= 3 |  | `vet.transit_count` |
| Planet-sized | Size from depth and star size (assuming no dilution) | within the cutoff | 10.73 | between [8.0, 22.4] |  | `vet.size` |
| Duration fits the star | Dip length vs what this star and period predict | within the cutoff | 0.933 | between [0.25, 2.0] |  | `vet.duration` |

### Other signals the search found

| Period (days) | Score (SDE) | Outcome |
| --- | --- | --- |
| 4.0491 | 12.3 | below this star's chance level (score 12.3 vs 14.9): noise alone makes signals this strong, so its test results mean little (quick tests: 12 tests within their cutoffs, 2 outside (Flat outside the dips and Seen every season)) |
| 301.3041 | 11.8 | below this star's chance level (score 11.8 vs 14.9): noise alone makes signals this strong, so its test results mean little (quick tests: 8 tests within their cutoffs, 4 outside (Flat outside the dips, Not one glitch, Seen every season and Enough dips), 2 not measured (Odd = even and Dips look alike)) |

### How this was made

DIPLO 0.14.0 (the Transit Trials toolkit), config `quick@12` (ships with DIPLO; steps: search, quick_tests, deep_tests; fingerprint e83726b73d59). TESS sectors used: 9, 10, 36, 63, 90, 99, 100 (light curve built by DIPLO from TESS images (TESScut), because NASA has no light curve for this star). Cutoffs: frozen files `periodic_gates_v11.yaml` and `deep_tests_v14.yaml` and `giant_gates_v3.yaml` and `pixel_lightcurve_v1.yaml`. Catalogues fetched: toi 2026-12-07T20:37:36.724426+00:00, ctoi 2026-12-07T20:37:37.857962+00:00, tce file date 2026-11-26T02:54:23Z, t16 2026-11-26T20:49:44Z, nasa_ps 2026-12-07T20:37:42.981585+00:00. Every number is in `results.json`; exact versions and file fingerprints are in `provenance.json`.

### How to credit this

Made with DIPLO 0.14.0 (Gathright, https://github.com/derek/diplo; how to cite: CITATION.cff there). Please also credit what DIPLO relies on: TESS data from MAST, Gaia (ESA), TRICERATOPS (Giacalone et al. 2021) and LEO-Vetter (Kunimoto et al. 2025).
