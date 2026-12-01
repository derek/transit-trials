# TTS-0059: TIC ids and Quick-Look coverage for the Gaia DR4 dip-search star list

**Result: 56,325 of the 57,165 stars on the Gaia DR4 Search 1 list (TTS-0058) now have a TESS Input Catalog
(TIC) id, and the MIT Quick-Look pipeline (QLP) has light curves for most of the brightest stars, G 13.5-14.0,
but almost none fainter.** In a typical sector QLP lists 75-84% of the G 13.5-14.0 stars, 6-15% of the G
14.0-14.5 stars and under 1% of anything fainter. So ready-made TESS light curves exist for roughly the brightest
14% of the list; for everyone else the release-day TESS check still has to cut its own photometry from the
images, as TTS-0058 recommended. This is preparation, not a search: no star was searched and nothing was found or
ruled out.

**Update, 1 December 2026 (second pass, hourly run):** the 7 catalogue patches that had timed out answered,
so **57,165 of 57,165 stars now have a measured TIC look-up: 57,132 have a TIC id** and 33 have no catalogue star
within 2" with a matching brightness. The same run downloaded the Quick-Look target list of **every** published
sector (1-105), so each star's Quick-Look sector count is now a measured number, not a lower limit. The picture did
not change: 9,028 stars (15.8%) have Quick-Look light curves, almost all of them brighter than G 14.5. Details in
"Second pass" below.

It also caught **three wrong TIC ids in TTS-0058's list**: its position match had paired three faint stars with a
neighbour 0.9-1.9" away, so the "NASA light curve" listed for them is mostly a different star's light.

## In plain words

Every TESS light curve is filed under a TIC number. TTS-0058 listed 57,165 Sun-like and orange dwarfs that Gaia
DR4 Search 1 will look at on 2 December, but could only give TIC numbers for 99 of them, because MAST's catalogue
service was down. Today it answered. With the TIC numbers in hand, this run checked which stars the Quick-Look
pipeline (a second, deeper set of ready-made TESS light curves) has processed.

## What was done

1. **TIC ids** (`scripts/ticcones.py`): every TIC v8.2 star brighter than TESS magnitude 17 in 399 cones of
   radius 0.5 deg tiling both patches (MAST `Catalogs.query_criteria`). 392 cones answered before the time box;
   the 7 that did not (all in the south patch) leave **808 south stars unmeasured** (`tic_v82 = -2`), never
   "no TIC". Each list star gets the nearest TIC star within 2" (TIC positions moved to Gaia's 2016 epoch with the
   TIC proper motion) whose Gaia magnitude agrees within 0.5 mag; a TIC row whose Gaia DR2 id equals the star's
   DR3 id wins outright. ARTIFACT and DUPLICATE rows are skipped; SPLIT rows count only on an exact id.
   (`scripts/match.py`)
2. **QLP coverage** (`scripts/qlptl.py`): QLP publishes a target list per sector at MAST
   (`hlsps/qlp/target_lists/sNNNN.csv`, ~56 MB each). MAST reset most whole-file downloads, so they were read in
   8 MB pieces. In the time box 14 sectors that see the CVZs arrived (north: 20, 26, 40, 53, 59; south: 1, 3, 5, 7,
   9, 27, 33, 67, 93), spread over TESS years 1-7. The others (including 13, 14, 39, 73, 86, which failed after 8
   retries per piece) are **unmeasured**, so "QLP sectors per star" here is a lower limit and only the per-sector
   fractions below are measured values.

## Numbers (from `numbers.json`, recomputed by `scripts/count_numbers.py` from `data/`)

| | North pole patch | South pole patch |
|---|---|---|
| Stars on the list | 31,654 | 25,511 |
| TIC look-up measured | 31,654 | 25,511 (24,703 on 28 Nov + 808 on 1 Dec) |
| ... TIC id found | 31,640 | 25,492 |
| ... no TIC star within 2" with matching brightness | 14 | 19 |
| ... TIC's Gaia DR2 id is not the star's DR3 id | 558 | 474 |
| G 13.5-14.0 in QLP, per sector (full-coverage sectors) | 3,589-3,916 of 4,643 (77-84%) | 2,580-2,784 of 3,429 (75-81%) |
| G 13.5-14.0 in QLP in at least one sampled sector | 4,199 of 4,643 (90%) | 3,354 of 3,429 (98%) |
| G 14.0-14.5 in QLP, per sector (full-coverage sectors) | 6.7-7.3% | 6.3-14.6% (14.5% in year 1, ~7% later) |
| G 14.0-14.5 in QLP in at least one sampled sector | 436 of 5,196 (8%) | 695 of 3,957 (18%) |
| G 14.5-16.5 in QLP in at least one sampled sector | 86 of 21,815 (0.4%) | 98 of 17,316 (0.6%) |

Sectors 26 and 3 cover only the edge of their patch, so they list far fewer stars. All fractions are from thousands
of stars, so their 95% ranges are within about 1-2 points.

**Check against TTS-0058.** Of the stars TTS-0058 had matched to a TESS-SPOC light curve and that were measured
here, 94 of 97 get the same TIC id. The three that differ (Gaia DR3 2159912497377810176, 5284101360953919744,
5284173825634891392) each have a TIC row with exactly their own Gaia id 0.1-0.3" away; TTS-0058's mutual-nearest
match without a brightness check had taken a neighbour 0.9-1.9" away (for the first, TIC 233725674, a star 3.6 mag
brighter). Use `tic_v82` from this run, not TTS-0058's `tic` column. The 1,023 stars whose TIC Gaia id differs
from their DR3 id are the case AGENTS.md warns about (DR2 and DR3 numbers are not always the same): matching by
DR3 number alone would have lost them.

The rows above for "in at least one sampled sector" include the 808 second-pass stars (same 9 south sectors).

## Second pass (1 December 2026)

**TIC ids for the last 808 stars** (`scripts/match_rest.py`). The 7 south cones that timed out on 28 Nov were found
from the list itself (every cone within 0.5 deg of an unmeasured star; exactly 7) and fetched again with the same
query; all answered (3,130-11,227 TIC rows each, about a minute each). The 808 stars were matched with exactly the
rules above; rows measured on 28 Nov were left byte-for-byte as they were (checked). Result, from
`data/match_rest_summary.json`:

| The 808 stars | |
|---|---|
| TIC id found | 807 |
| ... TIC row carries the star's own Gaia DR3 id | 798 |
| ... TIC's Gaia id differs (the DR2/DR3 case) | 9 |
| No TIC star within 2" with matching brightness | 1 (Gaia DR3 4658660492389887872, G 15.2) |
| Within 2" of the edge of the cones fetched (true match could lie outside them) | 0 |
| In a Quick-Look list in the 9 sampled south sectors | 141 (112 of 114 at G 13.5-14.0, 25 of 128 at G 14.0-14.5, 4 of 566 fainter) |

The Quick-Look lists for the 9 sampled south sectors were downloaded again and reproduce the 28 Nov answer for all
24,703 stars measured then, so the lists have not changed since.

**Quick-Look coverage from every sector** (`scripts/qlp_all.py`, new columns `qlp_sectors_all` and `n_qlp_all`;
-1 = no TIC id, so not measurable). MAST answered for all 105 published sectors this time (106-110 are not
published yet). 43 sectors see the north patch and 45 the south patch. From `data/qlp_all_summary.json`:

| Stars with a TIC id | North: in Quick-Look | North: median sectors | South: in Quick-Look | South: median sectors |
|---|---|---|---|---|
| G 13.5-14.0 | 4,210 of 4,639 (91%) | 38 | 3,466 of 3,540 (98%) | 38 |
| G 14.0-14.5 | 443 of 5,195 (9%) | 38 | 720 of 4,082 (18%) | 13 |
| G 14.5-15.0 | 23 of 5,458 | 25 | 51 of 4,402 | 22 |
| G 15.0-16.5 | 64 of 16,348 | 26-27 | 51 of 13,467 | 20-22 |
| All | 4,740 of 31,640 (15.0%) | | 4,288 of 25,492 (16.8%) | |

The sampled sectors had already found nearly every star: the full lists add 19 north stars and no south stars. So
the 28 Nov conclusion stands with measured numbers: ready-made Quick-Look light curves cover about one star in six,
nearly all brighter than G 14.5; the south G 14.0-14.5 stars that have one mostly have only year-1 sectors (median
13). All fractions come from thousands of stars, so their 95% ranges are within about 1-2 points.

## What it means for release day

- **Ready-made light curves for the brightest ~14%.** For G 13.5-14.0 stars, QLP light curves (via
  `lc.lightcurve(tic, 'qlp')`) cover most stars; note the toolkit reads SPOC columns, so QLP goes through the QLP
  adapter or `source='qlp'` (project memory); QLP sector 91+ files use `DET_FLUX`.
- **Everyone fainter needs TESScut**, run only on Search 1's Gaia survivors (TTS-0058's plan stands).
- **TIC ids are now ready** for the whole list (since the 1 Dec second pass; 33 stars have no TIC match), so
  release-day look-ups (TOI/TCE cross-match, `known.ffi_check`) need no cone searches.
- **Which stars have Quick-Look light curves**, and in how many sectors, is in `n_qlp_all` / `qlp_sectors_all`.

## What was not measured

- Nothing on the two CVZ lists any more (1 Dec): the 808 TIC ids and the unsampled Quick-Look sectors were
  measured in the second pass. Quick-Look sectors 106 and later were not published yet.
- The rest of the sky (still a long job, ledger line A4b).

## Files

- `data/tier1_ncvz_tic_qlp.csv.gz`, `data/tier1_scvz_tic_qlp.csv.gz`: TTS-0058's columns plus `tic_v82`
  (-1 = no TIC match, -2 = unmeasured), `tic_sep_arcsec`, `tic_ambiguous`, `tic_gaia_id_equal`,
  `qlp_sampled_sectors`, `n_qlp_sampled` (the 14 sampled sectors), and since 1 Dec `qlp_sectors_all`, `n_qlp_all`
  (every published sector). `data/match_summary.json`: the first pass's own summary (28 Nov, so it still shows 808
  unmeasured); `data/match_rest_summary.json` and `data/qlp_all_summary.json`: the 1 Dec second pass.
- The raw cone files (~80 MB) and QLP lists (~6 GB unfiltered) stay out of the repo; rerun the scripts to rebuild
  them (inputs: TTS-0058's `data/tier1_*.csv.gz`).
