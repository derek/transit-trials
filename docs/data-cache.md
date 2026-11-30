# The shared data cache (`lccache`)

In plain words: every search used to download its own copy of the same TESS light curves and star catalogues. `lccache` gives every run one way to get them. It looks in the cache first and downloads only what's missing.

`lccache` is the one copy of the download code that the toolkit uses (since 29 Nov 2026, DIPLO step 4); since the switch to DIPLO (30 Nov 2026) it is installed with the pinned DIPLO version, not kept in `tools/`. The project folder also holds a copy (`/mnt/project-files/shared-data/lccache.py`, full guide in its README there) for other scripts that import it from there; keep it identical to the installed `lccache` (`python3 -c "import lccache; print(lccache.__file__)"`). If it ever differs, the toolkit still loads its own copy. The data itself stays in the shared folder either way. Set `LCCACHE_ROOT` and `LCCACHE_BULK` to point it at your own folders.

```python
import sys; sys.path.insert(0, 'tools')      # or the project's shared-data folder
import lccache as lc

d = lc.lightcurve(38699429, 'tess-spoc')    # every FFI sector of this star, stacked
g = d.good()                                # only QUALITY == 0 cadences
for tic, d, err in lc.lightcurves(tics, 'tess-spoc', workers=6):
    if err: ...                             # archive outage: record as UNMEASURED
```

| Call | Gives |
| --- | --- |
| `lightcurve(tic, source)` | all cadences and columns, all sectors (`tess-spoc`, `spoc2min`, `qlp`) |
| `tesscut(tic, sectors, size=15)` | raw TESScut cutouts on local disk |
| `tic_info`, `twomass`, `gaia_for_tic`, `gaia_cone`, `vsx_cone` | star look-ups (use `gaia_for_tic`: TIC Gaia ids are DR2) |
| `gaia_dr4_for_tic(tic)` | the star's Gaia DR4 source id via DR4's `dr3_neighbourhood` (never the DR3 number); says how it matched (`_dr4_match`) ([gaia_dr4_release_day.md](gaia_dr4_release_day.md)) |
| `gaia_table(ids, table)`, `gaia_eb_cone(ra=, dec=)` | other Gaia DR3 per-star tables (orbits `nss_two_body_orbit`, `nss_acceleration_astro`, `vari_classifier_result`, `vari_eclipsing_binary`, `astrophysical_parameters`), batched 500 ids per query; Gaia eclipsing binaries near a position ([DATA_SOURCES.md](DATA_SOURCES.md)) |
| `lamost_cone(ra=, dec=)` | LAMOST DR5 spectra (Teff, logg, [Fe/H], radial velocity) near a position, northern sky only |
| `kervella_pma(ids)` | Hipparcos-Gaia proper-motion anomaly (Kervella et al. 2022) for Gaia DR3 ids, Hipparcos stars only |
| `kepler_products(tic)`, `kepler_lc(tic)` | Kepler and K2 long-cadence light-curve files for a star (one cached MAST query; none for most stars) and the stacked light curve (TESS time scale, local disk) |
| `ps1_cone(ra=, dec=)` | Pan-STARRS1 DR2 sources (seen twice or more) near a position, dec > -30; for looking at a case by hand (not used by the toolkit) |
| `toi_table()`, `ctoi_table()`, `tce_tables()` | ExoFOP lists (daily), all 342k SPOC TCEs (monthly); `df.attrs['fetched_utc']` says how fresh |
| `cached_url`, `cached_file` | any other small file |

Rules:
- Bulk data (light curves, cutouts, Gaia epoch photometry) stays on each machine's local disk (`~/.cache/lccache`, cap 30 GB). Only small shared look-ups go in the project folder (cap 0.5 GB). The whole project is limited to 10 GB.
- Star look-ups (TIC, Gaia, sector lists, cones, ...) are kept in a few packed SQLite files per kind in `shared-data/packs/<kind>/`, not one file per star: the project folder allows only 50,000 files. Each pack file is written whole and never edited, so several threads can write at once without locking (the network mount has none); `lc.compact_packs()` merges them, and writers do it automatically. `tools/pack_lookups.py` copied the old one-file-per-star look-ups in and checks they read back byte-identical; until those old files are deleted they are still read as a fallback.
- Outages raise `lc.FetchError` and are never cached. Record the star as unmeasured.
- Never hand-edit or delete cache files. Writes over a cap stop with `CacheFullError`; report it, don't raise the cap.
- Merging the index and pack files (tidying) is done by whichever writer notices it is due; since 29 Nov 2026 that writer first claims a lease file (`index/compact.lease`, `packs/<kind>/compact.lease`) so only one process tidies at a time, and two or more merged copies left by a race are merged by the next writer. Before this, eight processes tidied in the same second and left eight identical 103 MB copies of the index, which filled the shared folder past its cap. `compact_index()` run by hand still works without a lease and loses nothing.
- Novelty claims quote the `fetched_utc` of the list used.
- SkyBoT (asteroids): use VOTable output; the text output is empty both for "none" and for errors.
- Needs `pyarrow` for the TCE table.

Measured 26 Nov 2026: about 0.5 s per star from MAST versus 0.02 s from the cache; the ExoFOP TOI list takes 37 s to download versus 0.2 s cached.
