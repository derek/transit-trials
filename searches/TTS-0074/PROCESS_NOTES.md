# Process notes: the third-star sweep (29 Nov 2026)

New or changed steps, logged for the process guide (Derek's standing rule).

## New: choose the sample from the TESScut footprint before downloading
- Ask the TESScut sector API (no download) which sectors cover each catalogue position, and keep pairs with at least 3 sectors and at least 40 sectors (about 3 years) between the first and last. 2,295 of 2,423 pairs passed. It took about 9 minutes for 2,423 positions with 8 threads ([`scripts/footprint.py`](scripts/footprint.py)).
- The footprint counts every sector, including those where the star had no 2-minute light curve. Here only 1,696 of the 2,295 had 3 or more 2-minute sectors. Count the 2-minute sectors after the download and report both numbers.

## New: sorting the pairs that beat their own noise
Round 2 sorted its 18 survivors by eye. With 80 survivors this sweep wrote the rules down before reading the 80 orbit fits:
1. At least 7 sector averages: the light-travel orbit has 7 numbers.
2. The deeper and shallower eclipses move together: half their difference is under half their average. A turning (apsidal) orbit moves them in opposite directions.
3. The orbit is pinned down: period error under 10%, and a period no longer than 1.5 times the data span.
4. A believable third star: minimum mass under 5 Suns for a 2-Sun pair.

80 → 39 → 36 → 20 → 18. Code: the `sort80.csv` columns `enough`, `together`, `orbit_ok`, `phys_ok`.

## Changed: the shortlist cutoff scales with the data
The sample null's 95th percentile was 410, against 3,098 in round 2, because these pairs have about 5 to 9 sectors each instead of 15 to 40. Set the cutoff from the same sample's own null every time. Never reuse another round's number.

## Notes
- **Speed.** Footprint 9 min; download 18 min (6 threads); timing about 3 h 45 min for 2,295 pairs on 4 cores (the most-observed pairs first, so the early rate looks slow); sample null 45 min; 12-copy noise ceilings 70 min for 178 pairs; 80 orbit fits about 1 h; injections 20 min for 18; pixel cut-outs about 50 MB per sector.
- **Gaia ids.** A Gaia DR3 id written to CSV as a float loses its last digits (2.299096272724205e+18). Take ids from SIMBAD's "Gaia DR3" name or `lc.gaia_for_tic`, and keep them as text.
- **Shared cache.** `lc.gaia_for_tic` tried to write to the shared cache, which was over its 0.5 GB cap (0.98 GB). Nothing was written. Look-ups for 29 of 80 pairs failed and were redone from SIMBAD names.
- **Pixel cut-out race.** `pixel_fetch.py` prints a star's line before writing its Gaia neighbour file. A job that waits on the line can start too early: wait for the file.

## Case follow-up (29 Nov 2026, same day)
- **Wrong valley.** `fit_ltte.run_raw` tries 30 trial periods (100 days to 3 times the span) and polishes the best within -20% to +25%. For NLTT 51361 it settled on 230 days (scaled χ²r 11.7); a 160-period scan (`scripts/period_scan.py`, period held fixed at each) finds 322 days (χ²r 1.5). TIC 470124714 (764 d) and HD 22220 (1,348 d) did not move. The other candidates and the 80 sorting fits were not re-scanned.
- **A crash to know about.** At short trial periods with a large swing the mass function can need a third star over 100 Suns, and `brentq` raises; wrap it (the scripts return NaN for the minimum mass there).
- **Literature misses.** HD 22220 (Oblak et al. 2007) and NLTT 51361 (Irwin et al. 2018) were already published triples. The first was missed because the look-up searched "V* CU Cam" verbatim; the second was in the log but not read closely.
- **Light check.** `scripts/light_check.py` compares Gaia G, BP-RP and 2MASS Ks with main-sequence stars (Pecaut & Mamajek table, not stored; URL and sha256 in `data/light_check.json`), with each pair star giving at least its eclipse depth of the light and the depth ratio setting their surface-brightness ratio.
- **Speed.** Period scan 160 x 3 stars about 20 minutes on 4 cores; final fits 6 minutes; hold-out 8 minutes.
