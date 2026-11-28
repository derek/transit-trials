# TTS-0058: target list for the Gaia DR4 dip search (both TESS continuous-viewing zones)

**Result: the tier-1 star list for Gaia DR4 Search 1 now exists for the two patches of sky TESS watches all year,
57,165 Sun-like and orange dwarfs, but only 99 of them (0.17%) have a ready-made NASA TESS light curve.** For the
rest, the TESS check on release day has to cut its own photometry out of the full-frame images, and doing that in
advance for every star would take tens of terabytes. So the TESS check should run only on the few hundred stars that
Gaia's own dips put forward, not on the whole list. This is preparation, not a search: no star was searched for
dips and nothing was found or ruled out.

## In plain words

Gaia DR4 (out 2 December 2026) will, for the first time, publish every star's individual brightness snapshots.
Our planned Search 1 (in the project files, `discovery-gaia-dr4/PLAN.md`) looks for stars whose Gaia snapshots
dip, then uses TESS to find the period. Its first tier is faint Sun-like and orange dwarfs (Gaia magnitude 13.5 to
16.5, within about 3,300 light-years, or 1 kiloparsec), where older ground surveys stop. This run wrote down that list ahead of time for the
sky TESS sees best, and checked what TESS data each star has, so release day is not spent on preparation.

## What was done

1. **Star list (Gaia DR3, Heidelberg mirror).** Stars with Gaia G 13.5-16.5, parallax at least 1 mas (closer than
   ~1 kpc) measured to 5 sigma, colour BP-RP 0.45-1.8 (roughly F to mid-K), then a loose dwarf cut: absolute G
   between 1.0 mag brighter and 1.5 mag fainter than a straight-line main sequence (M_G = 2.9 (BP-RP) + 2.3; no
   reddening correction, so this is approximate). Two patches: within 6 deg of the north ecliptic pole (113 sq deg)
   and within 5 deg of the south ecliptic pole (79 sq deg; the south query was split into the seven cones in
   `data/scvz_cones.txt` after a single 6-deg query was dropped by the network, and the hexagon of cones only fully
   covers 5 deg). The dwarf cut removed only 1% (parallax and magnitude already exclude most giants).
2. **Which stars have a NASA full-frame light curve (TESS-SPOC).** Matched by position (Gaia moved back to epoch
   2000, mutual nearest within 2") against every published TESS-SPOC full-frame target list, sectors 1-86
   (`scripts/tl.py`; lists for sectors 87 and later are not published yet, MAST answers 404).
3. **TESScut coverage**, for a random 40 stars per patch (seed 7): which sectors' full-frame images cover them.
4. **Cache warm-up:** the TESS-SPOC light curves of the 99 matched stars, fetched through the shared cache
   (15-minute limit): 43 fetched, 27 failed with MAST connection resets, 29 not reached (`data/warm_spoc.log`).

## Numbers (from `numbers.json`, recomputed by `scripts/count_numbers.py` from `data/`)

| | North pole patch | South pole patch |
|---|---|---|
| Dwarfs listed | 31,654 | 25,511 |
| ... with a TESS-SPOC full-frame light curve | 66 | 33 |
| ... of those, G 13.5-14.0 | 39 of 4,643 | 23 of 3,543 |
| Gaia DR3 RUWE over 1.4 (wobbly or double) | 3,601 | 3,182 |
| Gaia DR3 already flags as variable (has DR3 snapshots) | 1,509 | 1,232 |
| TESScut sectors per star (40-star sample) | median 42 (36-43) | median 42 (38-45) |
| ... 30-min / 10-min / 200-s sectors (medians) | 13 / 11 / 18 | 12 / 12 / 18 |

Every one of the 80 sampled stars is covered by 36 or more TESS sectors (80 of 80; 95% range 95-100%).

## What it means for release day

- **The NASA light curves cover almost none of tier 1.** NASA's full-frame pipeline picks stars mostly brighter
  than these. The MIT Quick-Look pipeline (QLP) goes to TESS magnitude 13.5, about G 14, so it should cover part of
  the brightest half-magnitude; this could **not be measured** today (below).
- **TESScut is the only TESS route for most stars, and it is heavy.** From earlier runs, a 15x15-pixel cutout of one
  200-s sector is about 50 MB (10-min and 30-min sectors scale down with the number of images). With ~42 sectors per
  star that is roughly 1 GB per star, so pre-downloading tier 1 would need ~60 TB. It cannot be warmed in advance.
- **Recommendation for Search 1:** run the Gaia-only steps (search, upside-down null, gates GA0-GA7) on the whole
  list first, then cut out TESS images only for survivors, with small cutouts (5x5 pixels is ~9 times smaller) and
  the 200-s sectors first. A few hundred survivors is ~40 GB of local disk, which fits.
- About 11% of the list has RUWE over 1.4: those stars wobble or are unresolved pairs, which matters for the
  dilution correction of any dip.

## What was not measured

- **QLP coverage and TIC ids for the 57,066 stars without a TESS-SPOC match:** MAST's TIC catalogue service did not
  answer a single 3" cone in 170 s, and a 40-star QLP check (`scripts/qlpcheck.py`) timed out with no result
  (MAST also reset many file downloads during the run). Recorded as unmeasured; rerun `qlpcheck.py` when MAST is back.
- **The rest of the sky.** All-sky tier 1 is of order 10 million stars (a 12.6 sq deg test cone at mid Galactic
  latitude held 6,255); at ~30-80 s per few-degree cone on the Heidelberg mirror it needs a long job, not an hourly run.
- **The warm-up only helps this machine.** Light-curve files go to this session's local disk, which is discarded;
  what persists is the shared cache index (which star has which file at MAST).

## Files

- `data/tier1_ncvz.csv.gz`, `data/tier1_scvz.csv.gz`: the lists, one row per star, Gaia DR3 `source_id`, TIC id
  (only where a TESS-SPOC list matched, else -1), Gaia values, and the TESS-SPOC sectors. Also copied to the project
  files, `discovery-gaia-dr4/search1_tier1/`.
- `data/tesscut_sectors_*.json`: TESScut sectors for the 40-star samples.
- `scripts/`: `sel.py` (Gaia query, `q.py` helper), `tl.py` (target lists), `build.py` (dwarf cut + match),
  `tcsec.py` (TESScut), `warm.py` (cache), `qlpcheck.py` (QLP, not completed), `count_numbers.py`.

To regenerate: `python3 scripts/sel.py ncvz 270 66.560708 6`, the seven `scvz` cones, merge them within 5 deg of
(90, -66.560708), `python3 scripts/tl.py`, then `build.py` for each patch. Note: DR4 will give new source ids for
some stars; on release day the list is matched to DR4 through DR4's `dr3_neighbourhood` table.
