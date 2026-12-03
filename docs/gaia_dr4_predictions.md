# Gaia DR4 predictions: checklist

Written 2 Dec 2026, before Gaia DR4 was opened. Every prediction below is one the project wrote down in advance; each case's own page (`cases/TTC-NNNN/case.yaml`, `predictions:`) has the full reasoning, the date it was made and what would count against it. Replaced older forecasts are in [gaia_dr4_expectations/SUPERSEDED.md](gaia_dr4_expectations/SUPERSEDED.md).

**How to use this page:** each prediction has a `Status: unverified` line under it. When DR4 has been checked, change only that line, so the diff shows exactly what was settled. Use one of:

- `Status: confirmed (date, source)`
- `Status: missed (date, source)`
- `Status: unmeasured (date, why)`
- `Status: withdrawn (date, why)`

Report misses as well as hits, and quote the file or table the answer came from. These are candidates, not confirmed planets or stars.

## A quick guide to what Gaia can show us

- **Wobble:** a hidden companion tugs its star around a small loop on the sky. Loop sizes are in "mas", short for milliarcseconds: thousandths of an arcsecond.
- **Speed swings:** a companion also makes the star speed toward us and away from us over each orbit (km/s).
- **Brightness snapshots:** Gaia looked at each star dozens of times between 2014 and 2020. If one snapshot landed on an eclipse or a dip, the star should look a bit dimmer in it.

Each line starts with the catalog ID, then our own name for the case (linked to its page).

## 1. Repeating dips that might be planets: Gaia should see no hidden star at that period

A companion *star* in the same orbit would swing the main star's speed by the amount shown, so seeing that swing would rule the planet idea out. A planet is too light for Gaia to notice, so a clean result fits a planet but doesn't prove one. Numbers are the swing that would count against us.

- **TIC 38699429** ([Ember](https://derek.io/transit-trials/cases/ttc-0007/) · [Zenodo](https://doi.org/10.5281/zenodo.24621292)): one steady single star, no hidden companion.
  - Status: confirmed (2026-12-02, Gaia DR4 RUWE 1.04, no orbit or non-single-star solution; zenodo-dr4-checks/data/t_gaia_source.csv)
- **TIC 93622019** ([Goliath](https://derek.io/transit-trials/cases/ttc-0023/) · [Zenodo](https://doi.org/10.5281/zenodo.24694981)): dip every 2.124 days; a swing of 11.2 km/s or more rules it out.
  - Status: confirmed (2026-12-02, no DR4 orbit; 48 velocities cap the swing at about 7.7 km/s (95%), below 11.2; a brown dwarf is not excluded; zenodo-dr4-checks/data/rvstats.csv)
- **TIC 402710280** ([Outpost](https://derek.io/transit-trials/cases/ttc-0022/)): dip every 36.34 days; 5.4 km/s or more rules it out. A Strong candidate in our ladder; no Zenodo record yet.
  - Status: confirmed (2026-12-02, no DR4 orbit at 36.34 d; 23 speeds cap any swing at 0.6-0.9 km/s; DR4 fits an acceleration and jerk (significance 11.2), a sign of a wider companion; cases/TTC-0022/gaia_dr4/)
- **TOI-173.01** ([Limbo](https://derek.io/transit-trials/cases/ttc-0039/)): every 29.75 days; 4 km/s or more rules it out.
  - Status: unmeasured (2026-12-02, no dated speeds retrievable; the speed scatter caps any swing at 0.9-1.2 km/s, below 4; no DR4 orbit, RUWE 1.00; cases/TTC-0039/gaia_dr4/)
- **TOI-1434.01** ([Stutter](https://derek.io/transit-trials/cases/ttc-0040/)): every 29.87 days; no orbit and no swing of 0.87 km/s or more.
  - Status: unmeasured (2026-12-02, no DR4 orbit (confirmed part); no dated speeds retrievable, the speed scatter caps any swing at 0.2-0.45 km/s; cases/TTC-0040/gaia_dr4/)
- **TOI-2670.01** ([Sidecar](https://derek.io/transit-trials/cases/ttc-0037/)): every 12.93 days; a repeating swing of 1 km/s or more would mean two stars make the dip.
  - Status: unmeasured (2026-12-02, no dated speeds retrievable and the speeds are disturbed by the 0.2" companion, which DR4 lists separately; no orbit at 12.93 d; cases/TTC-0037/gaia_dr4/)
- **TOI-4505.01** ([Tremor](https://derek.io/transit-trials/cases/ttc-0041/)): every 19.47 days; 7.8 km/s or more rules it out. A quiet result only excludes companions above about 0.14 Suns, so it proves less here. Gaia should also still see a distant companion with an orbit of years.
  - Status: unmeasured (2026-12-02, no dated speeds retrievable and too much scatter to rule out 7.8 km/s; the distant companion is confirmed: DR4 orbit 636 d, about 0.23 Suns, adding almost no light; cases/TTC-0041/gaia_dr4/)
- **TOI-7930.02** ([Duet](https://derek.io/transit-trials/cases/ttc-0008/)): every 3.18 days; 14.8 km/s.
  - Status: confirmed (2026-12-02, no DR4 orbit, RUWE 0.97, speeds steady: swing at most about 1.7 km/s; cases/TTC-0008/gaia_dr4/)
- **TOI-7673.01** ([Marathon](https://derek.io/transit-trials/cases/ttc-0009/)): every 27.48 days; 3.8 km/s.
  - Status: confirmed (2026-12-03, no DR4 orbit, RUWE 1.00; 46 speeds scatter as their noise, capping any 27.5- or 55-day swing at 2.3-3.3 km/s (95%), below 3.8; from the summary scatter, as dated speeds aren't published; searches/TTS-0163/data/measured.json)
- **TOI-7900.01** ([Scorch](https://derek.io/transit-trials/cases/ttc-0011/)): every 11.24 days; 7.2 km/s.
  - Status: confirmed (2026-12-03, no DR4 orbit, RUWE 0.97; 59 speeds cap any 11.2- or 22.5-day swing at 3.1-4.9 km/s (95%), below 7.2; summary scatter; searches/TTS-0163/data/measured.json)
- **TIC 193980106** ([Solo](https://derek.io/transit-trials/cases/ttc-0012/)): a single dip, so no orbit at 118 to 166 days, with speeds flat to within about 1 km/s.
  - Status: unmeasured (2026-12-03, no DR4 orbit at any period (confirmed part), RUWE 1.03; the forecast needs dated speeds, which DR4 doesn't publish; the 11 speeds scatter as their noise but only cap a 118-166 day swing at 1.9-2.2 km/s, not the 1 km/s forecast; searches/TTS-0163/data/measured.json)
- **TOI-7552.01** ([Pebble](https://derek.io/transit-trials/cases/ttc-0013/)): every 13.17 days; 7.8 km/s.
  - Status: confirmed (2026-12-03, no DR4 orbit, RUWE 0.98; 28 speeds cap any 13.2- or 26.3-day swing at 2.9-3.4 km/s (95%), below 7.8; summary scatter, slightly above the noise; searches/TTS-0163/data/measured.json)
- **TOI-7879.01** ([Shadow](https://derek.io/transit-trials/cases/ttc-0014/)): every 11.18 days; 6.9 km/s.
  - Status: unmeasured (2026-12-03, no DR4 orbit, RUWE 1.19; its 57 speeds vary far more than their noise (16.7 vs 6.3 km/s), so the scatter can't rule out a 6.9 km/s swing, and without dates it can't be tied to the 11.18-day period; worth a closer look; searches/TTS-0163/data/measured.json)
- **TOI-7737.01** ([Blaze](https://derek.io/transit-trials/cases/ttc-0015/)): every 6.17 days; 5.1 km/s.
  - Status: unmeasured (2026-12-03, no DR4 orbit at 6.17 d; but its 33 speeds vary far more than their noise (19.7 vs 5.9 km/s) and DR4 fits a curved path (acceleration, significance 10.7), so a companion of some kind is there; without dates the swing can't be tied to the dip's period; worth a closer look; searches/TTS-0163/data/measured.json)
- **TOI-7871.01** ([Coinflip](https://derek.io/transit-trials/cases/ttc-0017/)): every 2.68 days; 9.2 km/s.
  - Status: confirmed (2026-12-03, no DR4 orbit; 29 speeds cap any 2.68- or 5.36-day swing at 4.2-6.5 km/s (95%), below 9.2; summary scatter; RUWE 3.08 hints at a wider companion or neighbour, which the forecast said doesn't count; searches/TTS-0163/data/measured.json)
- **TOI-7766.01** ([Dusk](https://derek.io/transit-trials/cases/ttc-0021/)): every 3.67 days; 7.8 km/s.
  - Status: confirmed (2026-12-03, no DR4 orbit, RUWE 1.01; 34 speeds cap any 3.67- or 7.35-day swing at 2.0-4.7 km/s (95%), below 7.8; summary scatter; searches/TTS-0163/data/measured.json)
- **TIC 445886244.01** ([Sprint](https://derek.io/transit-trials/cases/ttc-0024/)): every 1.47 days; 15.7 km/s.
  - Status: unmeasured (2026-12-03, no DR4 orbit, RUWE 1.02; the star is too faint for useful Gaia speeds (scatter 285 km/s against 15 km/s errors), so a 15.7 km/s swing can't be checked; searches/TTS-0163/data/measured.json)
- **TOI-2265.01** ([Mimic](https://derek.io/transit-trials/cases/ttc-0038/)): already ruled out by our tests; we expect Gaia to agree, with no swing above about 5 km/s at 1.659 days.
  - Status: confirmed (2026-12-02, speed scatter caps any swing at about 1.4 km/s, below 5; cases/TTC-0038/gaia_dr4/)

## 2. Gaia snapshots that landed inside a dip or eclipse

If a dip really is on that star, Gaia's snapshots taken during it should show it dimmer. A snapshot that stays at normal brightness would point at another star nearby.

- **TIC 38699429** (Ember): the one snapshot on 11 March 2018 (09:57 UTC) should be about 2.6% dimmer.
  - Status: confirmed (2026-12-02, snapshot 2.87 ± 0.71% dimmer, frozen test N6 pass; zenodo-dr4-checks/data/ember_n6.json)
- **TIC 93622019** (Goliath): snapshots in a dip about 0.9 to 1.2% dimmer.
  - Status: missed (2026-12-02, all 7 in-dip snapshots dimmer, but by 1.31 ± 0.02%, deeper than 0.9 to 1.2%; frozen test N6 pass; zenodo-dr4-checks/data/goliath_n6.json)
- **TOI-173.01** (Limbo): about 0.4 to 0.6% dimmer.
  - Status: unmeasured (2026-12-02, none of 77 snapshots falls inside a dip; cases/TTC-0039/gaia_dr4/limbo_snap.json)
- **TOI-7737.01** (Blaze): about 0.2 to 0.3% dimmer (a weak test).
  - Status: missed (2026-12-02, narrowly: the one snapshot surely in a dip is 0.31 ± 0.07% dimmer, just above 0.3% and inside its error; frozen test N6 pass; searches/TTS-0150/data/n6_results.json)
- **TOI-7766.01** (Dusk): about 0.3 to 0.4% dimmer.
  - Status: unmeasured (2026-12-02, none of 90 DR4 snapshots is surely inside a dip; searches/TTS-0150/data/n6_results.json)
- **TIC 445886244.01** (Sprint): about 1.2 to 1.6% dimmer.
  - Status: missed (2026-12-02, narrowly: 7 in-dip snapshots 1.67 ± 0.14% dimmer, just above 1.6% and inside its error; frozen test N6 pass; searches/TTS-0150/data/n6_results.json)
- **HD 34001** (Metronome): about 4% dimmer in eclipse.
  - Status: confirmed (2026-12-02, deep eclipse 4.7% (3 snapshots), shallow 4.1% (2); frozen test N6 pass; cases/TTC-0002/gaia_dr4/metronome_n6.json)
- **TIC 167304040** (Trinity): about 14 to 19% dimmer in eclipse.
  - Status: confirmed (2026-12-02, deep eclipse 19.5% (1 snapshot), shallow 14.1% (8); frozen test N6 pass; cases/TTC-0005/gaia_dr4/trinity_n6.json)
- **TIC 53820968** (Graze): about 2.4 to 2.8% dimmer in eclipse.
  - Status: confirmed (2026-12-02, deep eclipse 2.6 ± 0.2% (4 snapshots), shallow 2.5 ± 0.2% (7); frozen test N6 pass; searches/TTS-0150/data/n6_results.json)
- **TIC 64143368** (Stowaway): 0.38 to 0.50 magnitudes fainter in the deep eclipse.
  - Status: confirmed (2026-12-02, the snapshot 0.6 h from the middle of the deep eclipse is 0.42 mag fainter (32%); frozen test N6 pass; searches/TTS-0150/data/n6_results.json)
- **TIC 54041318** (Tandem), **TIC 324115214** (Pendulum), **TIC 399694500** (Cinder): eclipses visible in Gaia's brightness. Tandem about 4 to 5%.
  - Status: confirmed (2026-12-02, Tandem 4.1 ± 0.3% dimmer; Pendulum 1.4 ± 0.6% and Cinder 1.3 ± 1.0% too few snapshots to settle; cases/TTC-0029/gaia_dr4/p2_fold.json)

## 3. Eclipsing stars with a hidden third star: Gaia should see a wobble or speed swing

- **TIC 300560295** ([Carousel](https://derek.io/transit-trials/cases/ttc-0006/) · [Zenodo](https://doi.org/10.5281/zenodo.24675348)): a loop of 6.6 to 7.5 mas (most likely 7.0) every 5.79 to 5.85 years, tilted 108° (or its mirror image, 72°). Speed swing of 11.1 to 11.9 km/s. We archived this on 30 Nov, before the data.
  - Status: missed (2026-12-02, DR4 orbit matches period 5.85 ± 0.07 yr, loop 6.9 ± 0.3 mas and eccentricity, but tilt 109.1 ± 0.2° is about 1° past 108.9 and the swing is 8.5 ± 0.6 km/s, below 11.1; zenodo-dr4-checks/data/carousel_compare.txt)
- **HD 34001** ([Metronome](https://derek.io/transit-trials/cases/ttc-0002/)): a loop of 1.2 to 2.2 mas (most likely 1.6) every 622 to 624 days, with a speed swing of 11.2 to 11.9 km/s. A loop of 1.0 or less would mean the third star shines like a Sun.
  - Status: confirmed (2026-12-02, DR4 orbit 621.8 ± 1.2 d, loop 1.20 ± 0.01 mas, tilt 82°; swing not measured; cases/TTC-0002/gaia_dr4/)
- **EBLM J0629-67** ([Jitter](https://derek.io/transit-trials/cases/ttc-0004/)): the 18.3-day pair orbit seen again, not fit as a single star, plus a loop of 0.85 to 1.1 mas every 905 to 908 days and a swing of 9.5 to 10.5 km/s.
  - Status: confirmed (2026-12-02, 18.32-d pair orbit again; outer orbit 903.8 ± 2.5 d, e 0.53, loop 0.98 mas, closest pass 29 Jan 2018; swing 11.4 ± 1.2 km/s; tilt 115.9° about 1° past; cases/TTC-0004/gaia_dr4/)
- **TIC 167304040** ([Trinity](https://derek.io/transit-trials/cases/ttc-0005/)): Gaia should again list an acceleration or a long orbit. We can't forecast a loop size, because we don't know how much light the third star adds. Its 16-year orbit is longer than DR4's 5.5 years.
  - Status: confirmed (2026-12-02, DR4 acceleration-and-jerk solution, significance 11.0, RUWE 1.20; first scored missed from the 5-parameter fit during the TAP outage; cases/TTC-0005/gaia_dr4/t_nss_acceleration_astro.csv)
- **TIC 237290473** ([Waltz](https://derek.io/transit-trials/cases/ttc-0026/)): a loop of 0.7 to 1.3 mas every 1,329 to 1,347 days. An earlier hold-out test of ours missed; the case page shows it.
  - Status: missed (2026-12-03, DR4 orbit 1,371 ± 33 d, loop 0.99 ± 0.04 mas, tilt 84 ± 2°, all inside the forecast, but eccentricity 0.50 ± 0.07 against 0.27-0.32, and closest passes 7 May 2016 and 7 Feb 2020 (± 26 d), 1-3 months after the forecast windows; searches/TTS-0163/data/measured.json)
- **HD 160861** ([Beacon](https://derek.io/transit-trials/cases/ttc-0028/)): a long, oval path every 2,650 to 3,460 days, with a speed swing of 8.6 to 9.2 km/s.
  - Status: confirmed (2026-12-03, DR4 orbit 3,617 ± 535 d, eccentricity 0.741 ± 0.009, closest pass 6 Mar 2015 ± 9 d, loop 11.7 ± 2.3 mas, tilt 94°: period and loop sit just past the forecast range but inside their errors; a weak orbit (significance 5.0); speed swing not measured (no dated speeds or two-orbit speed fit); searches/TTS-0163/data/measured.json)
- **TIC 54041318** ([Tandem](https://derek.io/transit-trials/cases/ttc-0029/)): orbit again 284 to 291 days.
  - Status: confirmed (2026-12-02, DR4 orbit 288.90 ± 0.15 d; eclipse times follow it; cases/TTC-0029/gaia_dr4/)
- **TIC 324115214** ([Pendulum](https://derek.io/transit-trials/cases/ttc-0030/)): orbit of 256 to 266 days, clearly oval.
  - Status: confirmed (2026-12-02, DR4 orbit 262.67 ± 0.25 d, e 0.60; cases/TTC-0030/gaia_dr4/)
- **TIC 399694500** ([Cinder](https://derek.io/transit-trials/cases/ttc-0031/)): orbit of 590 to 635 days.
  - Status: confirmed (2026-12-02, DR4 orbit 614.5 ± 0.7 d; cases/TTC-0031/gaia_dr4/)
- **TIC 470124714** ([Chorus](https://derek.io/transit-trials/cases/ttc-0032/)): orbit of 745 to 785 days, loop 2.2 to 7.2 mas.
  - Status: missed (2026-12-03, DR4 orbit 774 ± 5 d and eccentricity 0.14 match, but the loop is 0.81 ± 0.02 mas, well under 2.2-7.2; by the forecast's own reading the third star is nearly as bright as the pair; searches/TTS-0163/data/measured.json)
- **HD 22220** ([Glare](https://derek.io/transit-trials/cases/ttc-0033/)): orbit of 1,335 to 1,365 days, loop 2.8 to 4.4 mas.
  - Status: confirmed (2026-12-03, DR4 orbit 1,347.7 ± 2.4 d, eccentricity 0.505 ± 0.008, loop 4.36 ± 0.03 mas; closest passes 9 Nov 2014 and 19 Jul 2018 ± 3 d, the second one day before its window; searches/TTS-0163/data/measured.json)
- **NLTT 51361** ([Huddle](https://derek.io/transit-trials/cases/ttc-0034/)): orbit of 318 to 326 days, loop 1.7 to 3.6 mas.
  - Status: confirmed (2026-12-03, DR4 orbit 322.7 ± 0.3 d, eccentricity 0.28 ± 0.02, loop 2.09 ± 0.02 mas; closest pass 29 Dec 2017 ± 3 d, 4 days after its window; DR4 also fits the 1.388-day pair's speed orbit; searches/TTS-0163/data/measured.json)
- **BD+70 1123** ([Anchor](https://derek.io/transit-trials/cases/ttc-0027/)): orbit of 1,028 to 1,052 days, loop up to about 4.3 mas if the third star is dark.
  - Status: confirmed (2026-12-03, DR4 orbit 1,047 ± 3 d, eccentricity 0.38 ± 0.02, loop 1.52 ± 0.02 mas, under the 4.3 mas of a dark third star, so it shines; searches/TTS-0163/data/measured.json)
- **TOI-1425** ([Sway](https://derek.io/transit-trials/cases/ttc-0019/)): still not a single star in Gaia's fit.
  - Status: confirmed (2026-12-03, DR4 RUWE 29.0, far above 1.4, and a speed-trend solution (TrendSB1); no orbit fitted; searches/TTS-0163/data/measured.json)
- **TOI-924** ([Mask](https://derek.io/transit-trials/cases/ttc-0020/)): the 12.12-day speed orbit again, with a swing of 20 to 28 km/s.
  - Status: confirmed (2026-12-03, DR4 speed orbit 12.1277 ± 0.0011 d, swing (semi-amplitude) 21.9 ± 0.7 km/s; DR4 also fits a strong curved path (acceleration, significance 235), a sign of the third star; searches/TTS-0163/data/measured.json)

**More leads with no case page yet** (loop sizes are minimums, for a dark third star):

- **BB Men** (TIC 141975903; `searches/TTS-0091/README.md`): a wobble of about 2 mas or more over 4 to 6 years.
  - Status: missed (2026-12-02, no DR4 orbit or acceleration: a plain single-star fit with high RUWE 4.2; wave2/bbmen in the project files)
  - 2026-12-03 (TTS-0160): confirmed with ESA bulk files (orbit and acceleration files of its sky patch read in full). Gaia DR4 brightness readings also time the 2016 eclipses about 40 minutes away from the timing model behind the forecast (+1,561 +- 40 s vs +3,999 s); in 2018-19 they agree with TESS. Third-star reading not supported.
- **BD+81 47** (`searches/TTS-0074/README.md`): orbit of 581 days, loop of at least 2.3 mas.
  - Status: missed (2026-12-03, no DR4 orbit or acceleration (new DR4 id 572053398603065728), only a poor single-star fit, RUWE 11.4; searches/TTS-0163/data/measured.json)
- **HD 210055** (TTS-0074): orbit of 1,342 days, loop of at least 1.3 mas.
  - Status: missed (2026-12-03, no DR4 orbit or acceleration, RUWE 5.9; DR4 only models its eclipses, at 4.476 d (twice our 2.238 d); searches/TTS-0163/data/measured.json)
- **TIC 366972961** (TTS-0074): orbit of 1,455 days, loop of at least 1.3 mas.
  - Status: confirmed (2026-12-03, DR4 orbit 1,445 ± 3 d, loop 1.82 ± 0.01 mas, plus the 2.513-day pair's two-star speed orbit; a published triple candidate, so a first timing orbit, not a new find; searches/TTS-0163/data/measured.json)
- **HD 228426** (TTS-0074): orbit of 517 days, loop of at least 0.9 mas.
  - Status: missed (2026-12-03, no DR4 orbit or acceleration, RUWE 2.19; searches/TTS-0163/data/measured.json)
- **V919 Cep** (TTS-0074): orbit of 682 days, loop of at least 0.8 mas.
  - Status: missed (2026-12-03, DR4 orbit 709.8 ± 2.5 d against 682 ± 11, and loop 0.49 ± 0.01 mas, under the dark-star minimum, as a shining third star would give; searches/TTS-0163/data/measured.json)
- **TIC 304862653** (TTS-0073): a Gaia orbit of 900 to 990 days.
  - Status: confirmed (2026-12-03, DR4 orbit 942.0 ± 0.6 d with speeds (AstroSpectroSB1); a weak test, as Gaia DR3 already listed a 943-day speed orbit; searches/TTS-0163/data/measured.json)

**Pairs with no third star expected**
- **TIC 53820968** ([Graze](https://derek.io/transit-trials/cases/ttc-0001/)): nothing unusual in Gaia's fit, and the 4.992-day speed orbit again.
  - Status: confirmed (2026-12-03, DR4 RUWE 0.99, no orbit or acceleration; DR4 publishes no speed orbit, so that half is not checkable (its eclipse model gives 4.99204 d); searches/TTS-0163/data/measured.json)
- **TIC 64143368** ([Stowaway](https://derek.io/transit-trials/cases/ttc-0003/)): no orbit under about 5 years, and the 6.62-day speed orbit again.
  - Status: confirmed (2026-12-03, no DR4 astrometric orbit, RUWE 1.35; DR4 speed orbit 6.6195 d, the eclipse period; searches/TTS-0163/data/measured.json)

## 4. Day-one searches (what we expect to find in the new data)

- **Known black holes:** Gaia's earlier black-hole finds should come back with better orbits, and the third one (BH3) should appear in the orbit list. Any new ones are probably lighter or fainter. Our chance of being first to find one is small, and we'll say so if we aren't.
  - Status: confirmed (2026-12-03, DR4 orbits for Gaia BH1 (185.33 ± 0.14 d; DR3 ± 0.31) and BH2 (1,276.9 ± 0.7 d; DR3 ± 45); BH3 is in the DR4 orbit list (4,143 ± 96 d); all 11 of our Search 4 leads are in the Gaia team's own list, so none is ours first; /mnt/project-files/discovery-gaia-dr4/blackholes/dr4_run/orbits.csv and NOVELTY_vs_DPAC.md)
- **Giant planets and brown dwarfs** found by wobble, a check of dips in Gaia's own light curves against TESS, and 17 timing leads (TTS-0090) to recheck. These are searches, not per-star predictions, so we'll report what they turn up.
  - Status: unverified
