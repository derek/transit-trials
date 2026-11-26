# Searches

Code and data for the searches that produced the stellar cases. A search can produce several cases, so it lives here and each case links back to it.

| Folder | What it is | Cases it produced |
|---|---|---|
| [`eb-search-2026-11-24/`](eb-search-2026-11-24/) | Search for new eclipsing binaries in TESS images (2,255 stars around RA 105°, Dec −30°); reproducibility package and VSX drafts | [TIC 53820968](../cases/TIC53820968/), [TIC 64143368](../cases/TIC64143368/) |
| [`third-body-search-2026-11-24/`](third-body-search-2026-11-24/) | Eclipse-timing search for hidden third stars in 280 eclipsing binaries (TESS southern continuous-viewing zone) | [TIC 300560295](../cases/TIC300560295/), [TIC 167208380](../cases/TIC167208380/), [TIC 55369219](../cases/TIC55369219/), [TIC 167304040](../cases/TIC167304040/) |
| [`kdwarf-planet-search-2026-11-26/`](kdwarf-planet-search-2026-11-26/) | Planet run 3: periodic-transit search of 4,557 nearby K dwarfs, with upside-down null | none (clean negative) |
| [`white-dwarfs-2026-11-26/`](white-dwarfs-2026-11-26/) | Short-transit search of 6,041 white dwarfs (Gaia, G < 17) in TESS 2-min data, with upside-down null and 600 injections. Clean negative: 9 signals above the noise, all known systems or blends | none (clean negative) |
| [`stellar-retest-2026-11-26/`](stellar-retest-2026-11-26/) | Re-test of all six with the lessons from the planet work: pixel tests, faint-neighbour limit, make-every-test-fail injections, noise baselines, star sizes vs eclipse shapes | all six |
| [`circumbinary-hunt-2026-11-26/`](circumbinary-hunt-2026-11-26/) | Search for planets orbiting both stars of 282 eclipsing binaries (southern continuous-viewing zone): eclipses removed, wandering dips searched. Clean negative, low sensitivity (known planet TOI-1338 b narrowly missed) | none |
| [`ttv-search-2026-11-26/`](ttv-search-2026-11-26/) | Transit-timing search of 346 TESS planets and candidates for hidden companions, with own-light-curve fake transits, held-out noise and injected wobbles. No new planet; two eclipsing star pairs with a probable third star | [TIC 382068562](../cases/TIC382068562/) (TOI-924), [TIC 350132371](../cases/TIC350132371/) (TOI-1425) |
| [`gdwarf-south-cvz-2026-11-26/`](gdwarf-south-cvz-2026-11-26/) | Hourly run: periodic-transit search of the 129 Sun-like dwarfs nearest the south ecliptic pole (T < 11), shared toolkit, with upside-down null. Clean negative; 508 more stars of the sample queued | none |
| [`exocomets-crumbling-2026-11-26/`](exocomets-crumbling-2026-11-26/) | Two searches for the dips other searches throw away: lopsided single dips (exocomets) on 8,371 A/F stars and changing-depth repeating dips (crumbling planets) on 1,795 K dwarfs, each with upside-down null and injections. Both clean negatives; exocomet sensitivity low | none |
| [`mdwarf-north-cvz-2026-11-26/`](mdwarf-north-cvz-2026-11-26/) | Hourly run: periodic-transit search of the 140 red dwarfs within 10° of the north ecliptic pole (T < 13) not searched by planet run 1; 92 had light curves. Clean negative (signals were star spin, eclipsing pairs or the ~100-day instrument signal) | none |
| [`mdwarf-north-cvz-qlp-2026-11-26/`](mdwarf-north-cvz-qlp-2026-11-26/) | Hourly run: the 48 north-pole red dwarfs skipped above (no TESS-SPOC light curve), searched with MIT Quick-Look (QLP) light curves, upside-down null and 40 fake planets. Clean negative (star spin, likely close binaries, ~100-day instrument signal) | none |

The third-body search scripts expect the TESS light curves in a local `lc/` folder (not committed). The re-test scripts expect them in `/home/user/work/lc/`; `stellar-retest-2026-11-26/scripts/getlc.py` downloads them again.
