# TTS-0059: TIC ids and Quick-Look coverage for the Gaia DR4 dip-search star list

**Result: 56,325 of the 57,165 stars on the Gaia DR4 Search 1 list (TTS-0058) now have a TESS Input Catalog
(TIC) id, and the MIT Quick-Look pipeline (QLP) has light curves for most of the brightest stars, G 13.5-14.0,
but almost none fainter.** In a typical sector QLP lists 75-84% of the G 13.5-14.0 stars, 6-15% of the G
14.0-14.5 stars and under 1% of anything fainter. So ready-made TESS light curves exist for roughly the brightest
14% of the list; for everyone else the release-day TESS check still has to cut its own photometry from the
images, as TTS-0058 recommended. This is preparation, not a search: no star was searched and nothing was found or
ruled out.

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
| TIC look-up measured | 31,654 | 24,703 (808 unmeasured) |
| ... TIC id found | 31,640 | 24,685 |
| ... no TIC star within 2" with matching brightness | 14 | 18 |
| ... TIC's Gaia DR2 id is not the star's DR3 id | 558 | 465 |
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

## What it means for release day

- **Ready-made light curves for the brightest ~14%.** For G 13.5-14.0 stars, QLP light curves (via
  `lc.lightcurve(tic, 'qlp')`) cover most stars; note the toolkit reads SPOC columns, so QLP goes through the QLP
  adapter or `source='qlp'` (project memory); QLP sector 91+ files use `DET_FLUX`.
- **Everyone fainter needs TESScut**, run only on Search 1's Gaia survivors (TTS-0058's plan stands).
- **TIC ids are now ready** for the whole list except 808 south stars, so release-day look-ups (TOI/TCE
  cross-match, `known.ffi_check`) need no cone searches.

## What was not measured

- TIC ids for 808 south-patch stars (7 MAST cones did not answer in the time box; rerun `scripts/ticcones.py`, it
  skips cones already saved).
- QLP lists for the unsampled sectors, so per-star QLP sector counts are lower limits.
- The rest of the sky (still a long job, ledger line A4b).

## Files

- `data/tier1_ncvz_tic_qlp.csv.gz`, `data/tier1_scvz_tic_qlp.csv.gz`: TTS-0058's columns plus `tic_v82`
  (-1 = no TIC match, -2 = unmeasured), `tic_sep_arcsec`, `tic_ambiguous`, `tic_gaia_id_equal`,
  `qlp_sampled_sectors`, `n_qlp_sampled`. `data/match_summary.json`: the matcher's own summary.
- The raw cone files (~80 MB) and QLP lists (~6 GB unfiltered) stay out of the repo; rerun the scripts to rebuild
  them (inputs: TTS-0058's `data/tier1_*.csv.gz`).
