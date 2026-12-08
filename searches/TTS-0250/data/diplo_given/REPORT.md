# TIC 382619547: a dip every 0.8138 days, measured

**Measured:** 16 tests within their cutoffs, 2 outside (Dip is on this star and Gaia: eclipsing neighbour), 1 not measured (Not a big diluted object). This report says what DIPLO measured and which frozen cutoff each test was compared with; it gives no verdict. A dip that stays within every cutoff is still only a signal, never a confirmed planet. To also get a tier, run again with a config that names a rule file (`rules:` in the config; the Transit Trials project's rules are rules/gauntlet.yaml in its repository).

**What this means:** The star dims by about 0.078% for 1.9 hours every 0.81 days, about 2.6 times as wide as Earth if it is a planet. It fails 2 tests (Dip is on this star and Gaia: eclipsing neighbour), which usually means something other than a planet makes it, such as a pair of stars eclipsing each other. The tests are strict and can also turn away a real planet; the report says what each one measured. 1 test could not be measured (Not a big diluted object): the data were missing or too noisy, or an archive did not answer (the report says which). That is never counted as a pass. It matches a signal already known (the TOI list or NASA's detection lists): a re-find, not a new find, which shows the hunt works. For a new find, try a star with no known planet. To see how small a planet this hunt could have caught, run "diplo missed TIC382619547" (planted fake planets, a few minutes). DIPLO could read 3 of the 8 TESS sectors that observed this star; the others have no light curve it reads yet.

## The star

TIC 382619547 is an orange dwarf, about 340 light-years away, in the constellation Crux ; 1.22 times the Sun's width, 4,461 K at the surface (the Sun: 5,772 K).

Read about it: ExoFOP https://exofop.ipac.caltech.edu/tess/target.php?id=382619547 · SIMBAD https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TIC+382619547

Warning: neighbouring stars add about 23% to this star's light (TIC contamination ratio: 0.23). TESS pixels are 21 arcseconds wide, so their light lands in the same pixels: a dip or wave may come from a neighbour, and every dip looks shallower than it is. For a first hunt, pick an uncrowded star ("diplo pick").

Not a new find: NASA's 2-minute detection list (SPOC TCEs) already holds a signal at this period (or a simple multiple of it).

## What it looks like

![lightcurve.png](lightcurve.png)

Top: every brightness measurement TESS took of this star, before DIPLO flattens the light curve; the orange ticks show where each dip should fall, and the orange points fall during a dip. Bottom: a zoom on a few orbits, drawn at the same scale for every star, so a restless star and a quiet one look different at a glance.

![fold.png](fold.png)

All the dips stacked on top of each other (folded on the period). A planet gives a flat-bottomed or rounded dip that is the same every time; the orange line is the average.

![odd_even.png](odd_even.png)

Odd-numbered dips beside even-numbered dips. If they differ in depth, the dips are probably two stars eclipsing each other, not one planet.

## The signal in plain words

- **How often:** a dip every 0.81 days.
- **How deep:** the star gets 0.078% dimmer (about 1 part in 1,288).
- **How long:** each dip lasts about 1.9 hours.
- **How many seen:** 82 dips in the TESS data.
- **How big, if it is a planet:** about 2.6 times Earth's width (between Earth and Neptune in size).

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
| Period | 0.81378 days |
| Dip depth | 776 ppm (0.0776%) |
| Dip length | 1.85 hours |
| Dips seen | 82 |
| Search score (SDE) | 16.0 (semi); this star's cutoff 12.0 |
| Estimated size | 2.6 Earth radii (from the fitted dip shape and the star's size) |

### Every test

Cheapest first. Each value is compared with its frozen cutoff. "Not measured" means the data or an archive was missing; it is never treated as within the cutoff. "Info" lines are recorded with no cutoff.

| Test | What it checks | Outcome | Value | Cutoff | Note | Id |
| --- | --- | --- | --- | --- | --- | --- |
| Search strength | How far the dip stands above the noise of the search itself | within the cutoff | 16.04 | > 12.0 |  | `search.sde` |
| Not already known | Not a TOI/CTOI at this period or any ratio up to 10 | info | 0.8138 | no period match | not in the catalogues checked | `novelty.known_object` |
| Not in NASA's 2-minute detection list | No SPOC TCE at this period (any ratio up to 10) or dip time. This list covers 2-minute targets only; NASA's full-frame search is the separate 'NASA full-frame detection list' row | info | 0.8138 | no period match | already known: matches a catalogued signal | `novelty.spoc_tce` |
| Is a dip | The folded signal goes down, not up | within the cutoff | 0.0007762 | > 0 |  | `vet.depth_positive` |
| Signal-to-noise | Total transit signal over the noise | within the cutoff | 16.72 | > 7 |  | `vet.snr` |
| Odd = even | Alternate dips have the same depth (unequal = eclipsing pair at twice the period) | within the cutoff | 2.022 | < 3 |  | `vet.odd_even` |
| No secondary eclipse | Nothing dims at half-phase | within the cutoff | -0.4816 | < 3 |  | `vet.secondary` |
| Flat outside the dips | No other structure in the folded light curve | within the cutoff | 2.818 | < 3 |  | `vet.oot_chi2` |
| Not the star spinning | Period is not the star's rotation, 2x or 1/2x | within the cutoff | 14.18 | not P,2P,P/2 with power>0.05 |  | `vet.rotation_alias` |
| Not a starspot echo | Period is not 3-25x or 1/3-1/4x the star's spin | within the cutoff | 0.0574 | P not n x or 1/n x spin (n 3-25, 1/n 3-4) within 0.0005 with power>0.05 |  | `vet.spot_echo` |
| G1_mirror |  | within the cutoff | 2.176 | other way up < 7.0 or < 0.5 x own strength |  | `G1_mirror` |
| Not one glitch | No single dip gives > 30% of the signal | within the cutoff | 0.1446 | < 0.3 |  | `vet.single_event` |
| Dips look alike | Median / mean single-dip depth | within the cutoff | 1.015 | > 0.5 |  | `vet.consistency` |
| Seen every season | Each observing season detects it on its own | within the cutoff | 6.74 | each > 2 |  | `vet.season_snr` |
| Enough dips | At least 3 transits observed | within the cutoff | 82 | >= 3 |  | `vet.transit_count` |
| Planet-sized | Size from depth and star size (assuming no dilution) | within the cutoff | 3.716 | < 8 |  | `vet.size` |
| Duration fits the star | Dip length vs what this star and period predict | within the cutoff | 0.7928 | between [0.25, 2.0] |  | `vet.duration` |
| Shape fits the star | Star density from the transit shape vs the measured star | within the cutoff | 0.5496 | best shared density within 3 sigma (profile + star); b < 0.9 | fit rho 0.55, star rho 0.37 (solar), b 0.36; the dip allows 0.09-1.45 (3 sigma) | `stellar.density_match` |
| Oval orbit needed | Smallest eccentricity that would make the transit fit the measured star; the density test assumes a circle (info only) | info | 0.1289 | information only | the transit reads the star as 1.48 times its measured density (denser); an orbit with eccentricity of at least 0.13 would explain that (1-sigma range 0.00 to 0.28). The density test assumes a circle. | `stellar.density_eccentric` |
| Not a big diluted object | Larger objects at any dilution and grazing angle fit worse | not measured | -7.835 | min dchi2(k>=0.3) > 9; V-flat dchi2 > 0 | light curve too noisy to rule out a large body (large-k dchi2 -7.8, V-minus-flat 0.6) | `shape.radius_ratio` |
| Dip is on this star | Difference images: which Gaia star dims | outside the cutoff | 1.402e+04 | target best host; others dchi2 > 9; control on target | dip is on Gaia DR3 6054414809357211904 (G=15.1, 38.7" away), not the target | `pixel.host` |
| Image offset | Shift of the dimming spot from the target (arcsec) | info | 40.43 | arcsec | median offset over 8 sectors; median single-sector error 1.0" | `pixel.centroid` |
| Missing light sits on this star | Our own photometry: share of the missing light inside one pixel, against a fake dip planted on the target and one pixel away | info | -1.121 | score at least 4 sigma above 0.5 (1 = on target, 0 = 1.0 px away) | Recorded only, not part of the verdict. Result: fail. 0.14 of the missing light is inside 1.0 px; a planted dip gives 0.44 on the target and 0.30 one pixel away (score -1.12 +- 0.12, 8 sectors) | `pixel.aperture_growth` |
| Neighbour circles | Bright-enough neighbours whose own circle does not exclude them | info | 1 | 0 | 8 neighbours bright enough to cause the dip and at least 1.5 px away were measured; 1 not excluded by a circle centred on them | `pixel.neighbour_aperture` |
| Faint neighbours | Stars bright enough to cause the dip that the pixels do not exclude | info | 15 | 0 | 57 catalogued stars within dmag 7.8; 15 not excluded by the pixels | `pixel.faint_neighbour` |
| LEO-Vetter | Independent automatic vetter, second opinion | within the cutoff | 11.61 | no FA/FP flag | FA=False FP=False | `vet.leo` |
| Seen again in held-out data | Timing fixed from half of the dips, depth measured where the other half must fall; both directions | info | 2.98 | both halves: S/N >= 3 and depth within x0.5-2.0 of the other half's fit | Recorded only, not part of the verdict. Result: not measured. not decisive: weaker direction S/N 3.0, depth 0.32 of the fitted half (a pass needs S/N 3 and a ratio of 0.5-2.0) | `holdout.split_half` |
| Gaia wobble (RUWE) | Gaia position fit worse than for a single star: hint of an unseen companion (info only) | info | 0.7936 | flag above 1.5754 | not flagged: ruwe = 0.7936 | `gaia.ruwe` |
| Gaia double image | Share of Gaia scans that saw two peaks: a close pair (info only) | info | 0 | flag above 16 | not flagged: ipd_frac_multi_peak = 0 | `gaia.ipd_multi_peak` |
| Gaia image shape | Image shape changes with scan angle: an unresolved pair (info only) | info | 0.02431 | flag above 0.0937 | not flagged: ipd_gof_harmonic_amplitude = 0.02431 | `gaia.ipd_harmonic` |
| Gaia orbit | Gaia measured an orbit or acceleration; an orbit at the transit period with a companion above 13 Jupiter masses rules the candidate out (deep_tests_v4); otherwise info only | info | 0 | non_single_star == 0 | not flagged: Gaia found no orbit, acceleration or eclipse | `gaia.companion` |
| Gaia: star is an eclipsing pair | The target itself is in Gaia's eclipsing-binary list (info only) | info | 0 | no Gaia EB at the transit period | not flagged: target not in the Gaia DR3 eclipsing-binary list | `gaia.eb_target` |
| Gaia: eclipsing neighbour | A Gaia eclipsing binary within 2' at the same period, bright enough: rules the candidate out (deep_tests_v4) | outside the cutoff | 1 | vetting_gates_v1 gaia_eb_neighbour | Ruled out by Gaia: 1 Gaia EB(s) within 2' at the same period, bright enough | `gaia.eb_neighbour` |
| Gaia speed scatter | Spread of Gaia's speed measurements: above 8.4 km/s a star, not a planet, is pulling it: rules the candidate out (deep_tests_v4); no Gaia speeds = not measured, no effect | info | 1.702 | vetting_gates_v1 gaia_rv_scatter | not flagged: epoch scatter 1.70 km/s vs cut 8.4157 | `gaia.rv_epoch_scatter` |
| Gaia variability class | Gaia saw the star vary on its own, and what kind of variable it looks like (info only) | info | 0.5084 |  | FLAGGED: VARIABLE; Gaia best class RS (score 0.51) | `gaia.variability` |
| Hipparcos-Gaia wobble | Change in the star's motion between Hipparcos (1991) and Gaia (2016): an unseen companion on a years-long orbit (info only) | info |  | S/N <= 3 | not measured: not a Hipparcos star (Kervella et al. 2022 lists only those) | `gaia.pm_anomaly` |
| Star size, second opinion | Our star radius vs Gaia DR3's own (FLAME) radius (info only) | info | 1.266 | within 3 sigma or 10% | not flagged: our radius 1.23 vs Gaia FLAME 1.27 solar radii (3% apart, 0.4 sigma) | `stellar.gaia_radius` |
| Star temperature, second opinion | TIC temperature vs Gaia DR3's own (from its spectrometer when clean, else its prisms) (info only) | info | 4565 | within 400 K | not flagged: TIC 4461 K vs Gaia GSP-Phot 4565 K (104 K apart) | `stellar.gaia_teff` |
| Star temperature, LAMOST | TIC temperature vs a LAMOST spectrum (info only) | info |  |  | not measured: outside the LAMOST sky (dec -62.9) | `stellar.lamost_teff` |
| Star size, LAMOST | Surface gravity from our star size vs a LAMOST spectrum: low gravity means a bigger star (info only) | info |  |  | not measured: outside the LAMOST sky (dec -62.9) | `stellar.lamost_logg` |
| Star speed, LAMOST | Speed change between LAMOST spectra on different nights: a sign of a companion star (info only) | info |  |  | not measured: outside the LAMOST sky (dec -62.9) | `stellar.lamost_rv` |
| Kepler/K2: same dips years earlier | The dips looked for in Kepler or K2 data (2009-2018, sharper pixels): missing or much shallower points to a neighbour (info only) | info |  |  | not measured: Kepler and K2 never watched this star | `kepler.transit` |
| Kepler/K2: second eclipse | A second dip half an orbit later in Kepler or K2 data: a sign of an eclipsing pair (info only) | info |  |  | not measured: Kepler and K2 never watched this star | `kepler.secondary` |
| Kepler/K2: alternating depths | Odd and even dips of different depth in Kepler or K2 data: a sign of an eclipsing pair (info only) | info |  |  | not measured: Kepler and K2 never watched this star | `kepler.odd_even` |
| NASA full-frame detection list | Whether NASA's own full-frame search (TESS-SPOC) already flagged this star at this period (info only; a match means the detection is not new) | info | 0 | information only | no TESS-SPOC full-frame detection report for this star (MAST, fetched 2026-12-08T04:46:10Z) | `known.ffi_tce` |

### How this was made

DIPLO 0.15.0 (the Transit Trials toolkit), config `quick@13` (ships with DIPLO; steps: search, quick_tests, deep_tests; fingerprint c8b0cf662cbd). TESS sectors used: 11, 37, 38 (NASA's TESS-SPOC and SPOC light curves). Cutoffs: frozen files `periodic_gates_v11.yaml` and `deep_tests_v15.yaml` and `giant_gates_v3.yaml` and `pixel_lightcurve_v1.yaml`. Catalogues fetched: toi 2026-12-07T20:37:36.724426+00:00, ctoi 2026-12-07T20:37:37.857962+00:00, tce file date 2026-11-26T02:54:23Z, t16 2026-11-26T20:49:44Z, nasa_ps 2026-12-07T20:37:42.981585+00:00. Every number is in `results.json`; exact versions and file fingerprints are in `provenance.json`.
TESS also observed this star in sectors 64, 65, 99, 100, 101, which have no SPOC or TESS-SPOC light curve; DIPLO does not read those sectors yet.

### How to credit this

Made with DIPLO 0.15.0 (Gathright, https://github.com/derek/diplo; how to cite: CITATION.cff there). Please also credit what DIPLO relies on: TESS data from MAST, Gaia (ESA), TRICERATOPS (Giacalone et al. 2021) and LEO-Vetter (Kunimoto et al. 2025).
