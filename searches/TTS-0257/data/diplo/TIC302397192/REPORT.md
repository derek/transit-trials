# TIC 302397192: a dip every 191.5435 days, measured

*Light curve built by DIPLO from TESS images, not a NASA light curve (NASA has no light curve for this star). The box is centred on the star's catalogue position; this star gives 11-13% of the light in it, and the rest was removed. Settings: `pixel_lightcurve_v1.yaml`.*

**What this means:** The star dims by about 1.3e+04% for 22.1 hours every 191.54 days. It is not stronger than what noise alone makes on this star, so it may well be noise. It fails 5 tests (Flat outside the dips, Seen every season, Enough dips, Planet-sized and Duration fits the star), which usually means something other than a planet makes it, such as a pair of stars eclipsing each other. The tests are strict and can also turn away a real planet; the report says what each one measured. 3 tests could not be measured (Odd = even, No secondary eclipse and Dips look alike): the data were missing or too noisy, or an archive did not answer (the report says which). That is never counted as a pass. To see how small a planet this hunt could have caught, run "diplo missed TIC302397192" (planted fake planets, a few minutes).

**Measured:** 6 tests within their cutoffs, 5 outside (Flat outside the dips, Seen every season, Enough dips, Planet-sized and Duration fits the star), 3 not measured (Odd = even, No secondary eclipse and Dips look alike). This report says what DIPLO measured and which frozen cutoff each test was compared with; it gives no verdict. A dip that stays within every cutoff is still only a signal, never a confirmed planet. To also get a tier, run again with a config that names a rule file (`rules:` in the config; the Transit Trials project's rules are rules/gauntlet.yaml in its repository).

**Below the chance level:** its search score (13.8) is not above this star's chance level (14.9, from the same search on the light curve turned upside down). Noise alone makes signals this strong, so the tests below say little about it, whether they pass or not.

## The star

TIC 302397192 is an orange dwarf, about 462 light-years away, in the constellation Camelopardalis; 0.71 times the Sun's width, 4,042 K at the surface (the Sun: 5,772 K).

Read about it: ExoFOP https://exofop.ipac.caltech.edu/tess/target.php?id=302397192 · SIMBAD https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TIC+302397192

Warning: neighbouring stars give MORE light than this star (TIC contamination ratio: 4.2). TESS pixels are 21 arcseconds wide, so their light lands in the same pixels: a dip or wave may come from a neighbour, and every dip looks shallower than it is. For a first hunt, pick an uncrowded star ("diplo pick").

## What it looks like

![lightcurve.png](lightcurve.png)

Top: every brightness measurement TESS took of this star, before DIPLO flattens the light curve; the orange ticks show where each dip should fall, and the orange points fall during a dip. Bottom: a zoom on a few orbits, drawn at the same scale for every star, so a restless star and a quiet one look different at a glance.

![fold.png](fold.png)

All the dips stacked on top of each other (folded on the period). A planet gives a flat-bottomed or rounded dip that is the same every time; the orange line is the average.

![odd_even.png](odd_even.png)

Odd-numbered dips beside even-numbered dips. If they differ in depth, the dips are probably two stars eclipsing each other, not one planet.

## The signal in plain words

- **How often:** a dip every 191.54 days.
- **How deep:** the star gets 1.3e+04% dimmer (about 1 part in 0).
- **How long:** each dip lasts about 22.1 hours.
- **How many seen:** 1 dips in the TESS data.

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
| Period | 191.54355 days |
| Dip depth | 132779318 ppm (1.33e+04%) |
| Dip length | 22.06 hours |
| Dips seen | 1 |
| Search score (SDE) | 13.8 (coherent); this star's cutoff 14.9 |

### Every test

Cheapest first. Each value is compared with its frozen cutoff. "Not measured" means the data or an archive was missing; it is never treated as within the cutoff. "Info" lines are recorded with no cutoff.

| Test | What it checks | Outcome | Value | Cutoff | Note | Id |
| --- | --- | --- | --- | --- | --- | --- |
| Search strength | How far the dip stands above the noise of the search itself | outside the cutoff | 13.81 | > 14.86 |  | `search.sde` |
| Not already known | Not a TOI/CTOI at this period or any ratio up to 10 | info | 191.5 | no period match | not in the catalogues checked | `novelty.known_object` |
| Not in NASA's 2-minute detection list | No SPOC TCE at this period (any ratio up to 10) or dip time. This list covers 2-minute targets only; NASA's full-frame search is the separate 'NASA full-frame detection list' row | info | 191.5 | no period match | not in the catalogues checked | `novelty.spoc_tce` |
| Is a dip | The folded signal goes down, not up | within the cutoff | 132.8 | > 0 |  | `vet.depth_positive` |
| Signal-to-noise | Total transit signal over the noise | within the cutoff | 6408 | > 7 |  | `vet.snr` |
| Odd = even | Alternate dips have the same depth (unequal = eclipsing pair at twice the period) | not measured | nan | < 3 |  | `vet.odd_even` |
| No secondary eclipse | Nothing dims at half-phase | not measured | nan | < 3 |  | `vet.secondary` |
| Flat outside the dips | No other structure in the folded light curve | outside the cutoff | 2.733e+04 | < 3, or red-noise version < 3 and leftovers < 10% of the dip |  | `vet.oot_chi2` |
| Not the star spinning | Period is not the star's rotation, 2x or 1/2x | within the cutoff | 14.12 | not P,2P,P/2 with power>0.05 |  | `vet.rotation_alias` |
| Not a starspot echo | Period is not 3-25x or 1/3-1/4x the star's spin | within the cutoff | 13.57 | P not n x or 1/n x spin (n 3-25, 1/n 3-4) within 0.0005 with power>0.05 |  | `vet.spot_echo` |
| G1_mirror |  | within the cutoff | 0.6213 | other way up < 7.0 or < 0.5 x own strength |  | `G1_mirror` |
| Not one glitch | No single dip gives > 30% of the signal | within the cutoff | 1 | < 1.5 |  | `vet.single_event` |
| Dips look alike | Median / mean single-dip depth | not measured | nan | > 0.5 |  | `vet.consistency` |
| Seen every season | Each observing season detects it on its own | outside the cutoff |  | >=2 seasons |  | `vet.season_snr` |
| Enough dips | At least 3 transits observed | outside the cutoff | 1 | >= 3 |  | `vet.transit_count` |
| Planet-sized | Size from depth and star size (assuming no dilution) | outside the cutoff | 889.6 | < 8 |  | `vet.size` |
| Duration fits the star | Dip length vs what this star and period predict | outside the cutoff | 2.551 | between [0.25, 2.0] |  | `vet.duration` |

### How this was made

DIPLO 0.15.0 (the Transit Trials toolkit), config `quick@13` (ships with DIPLO; steps: search, quick_tests, deep_tests; fingerprint c8b0cf662cbd). TESS sectors used: 19, 20, 26, 40, 47, 53, 59, 60, 73 (light curve built by DIPLO from TESS images (TESScut), because NASA has no light curve for this star). Cutoffs: frozen files `periodic_gates_v11.yaml` and `deep_tests_v15.yaml` and `giant_gates_v3.yaml` and `pixel_lightcurve_v1.yaml`. Catalogues fetched: toi 2026-12-07T20:37:36.724426+00:00, ctoi 2026-12-07T20:37:37.857962+00:00, tce file date 2026-11-26T02:54:23Z, t16 2026-11-26T20:49:44Z, nasa_ps 2026-12-07T20:37:42.981585+00:00. Every number is in `results.json`; exact versions and file fingerprints are in `provenance.json`.

### How to credit this

Made with DIPLO 0.15.0 (Gathright, https://github.com/derek/diplo; how to cite: CITATION.cff there). Please also credit what DIPLO relies on: TESS data from MAST, Gaia (ESA), TRICERATOPS (Giacalone et al. 2021) and LEO-Vetter (Kunimoto et al. 2025).
