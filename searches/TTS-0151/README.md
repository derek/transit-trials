# TTS-0151: Do Gaia DR4's new star sizes change our planet sizes? (Gaia B6, every case)

**Result:** no case's headline number changes. Gaia DR4 gives a star size (FLAME radius) for all 41 case stars,
and for the 22 cases that quote a star size, the two agree within 5% for 11 and within 10% for 18. DR4's sizes run
slightly larger than ours overall (median ratio 1.03; middle two-thirds 1.00 to 1.10). Only Duet (TTC-0008) differs
by more than our flag rule allows (0.777 vs 0.62 solar radii), and there Gaia is the side that looks wrong: DR4
fitted the star as a 6,000 K Sun-like star, while its infrared brightness and the TESS catalogue say it is a
4,000 K K dwarf. Three other cases differ by more than 10% but within DR4's own error range: Ember (+11%), Whisper
(+13%) and Goliath (+15%, a gap the Goliath page already shows using Gaia DR3's very similar 1.41). Information only:
no case changes tier, and this is not a vetting test.

Gaia B6 in the hourly ledger. The previous try (2 Dec 16:50 UTC) got no data because both Gaia query services
were overloaded on release day; this run read Gaia's bulk download files instead.

## Why star sizes matter

TESS measures how much light a planet blocks, which gives the planet's size *relative to its star*. To turn that
into Earth radii we multiply by the star's size. So if a star is 10% bigger than we thought, the planet is 10%
bigger too, at the same dip depth. Gaia DR4 (public 2 Dec 2026) brings new star sizes worked out from each star's
distance, brightness and colours (the FLAME method).

## What was done

1. **DR4 ids:** the 41 case stars' DR4 numbers from TTS-0148 (`searches/TTS-0148/data/dr4_ids.csv`).
2. **Getting the data without the query services:** ESA's query service (TAP) refused every anonymous query
   (error 429, "50 jobs in queue"), Heidelberg's copy reset the connection, and the Potsdam copy was down for
   maintenance (17:50 UTC). ESA also publishes DR4 as bulk Parquet files on its download site
   (`cdn.gea.esac.esa.int/Gaia/gdr4/`). They are grouped by sky area: a Gaia source id carries its HEALPix sky
   pixel (`source_id >> 35`), and each file's folder name spells out a pixel path, so each star's file follows
   from its id (`scripts/locate.py`). Rather than download whole files (~100 MB each), `scripts/rr.py` reads only
   the part of each file that holds the star (HTTP range requests, guided by the source-id range stored for
   each block of rows). All 41 stars were found in 39 files of the `ApXp` table (`data/apxp_files.csv` lists
   them with ESA's own checksums) in about 30 seconds (`scripts/fetch_all.py` -> `data/dr4_ap_xp.csv`, every
   column). The project's DR4 search thread reported that the same route reproduced TAP answers for other DR4
   tables exactly (120 of 120 rows); not re-checked here.
3. **Comparison:** `scripts/compare.py` sets each case's star size (from its case.yaml facts, gathered on 2 Dec in
   `data/old.csv`, with the file each came from) against DR4's FLAME radius and its range, and rescales the planet
   size by the ratio (same dip depth). `scripts/analyse.py` applies the flag rule and writes `data/b6_result.csv`
   and `data/b6_summary.json`.
4. **Flag rule** (adapted from the DR3 check in `calibration/star_params_v1.yaml`, which flags when the two sizes
   are more than 10% *and* more than 3 sigma apart): our own error bars are not in `old.csv`, so only DR4's
   half-range is used. That flags more readily than the DR3 rule would. Two measured cautions are attached to
   DR4 numbers: FLAME gave no mass (the star is outside its model grid), or DR4's temperature is more than 400 K
   from the temperature the case used.
5. **Verdict rows:** 41, test `stellar.gaia_dr4_radius` (new, info only), run
   `2026-12-02_gaia-dr4-star-sizes-cases_5a040d`.

## Results (22 cases that quote a star size)

Source: `data/b6_result.csv`. Planet size at the same dip depth; "DR4 range" is FLAME's own lower-upper range.

| Case | Our star size | DR4 FLAME (range) | Ratio | Planet size: ours -> with DR4 | Note |
|---|---|---|---|---|---|
| Ember (TTC-0007) | 0.166 | 0.185 (0.172-0.199) | 1.11 | 3.07 -> 3.42 Earth radii | DR4 gives no mass: outside FLAME's model grid (2,870 K) |
| Duet (TTC-0008) | 0.62 | 0.777 (0.774-0.779) | 1.25 | 1.45 -> 1.82 | **flagged**; DR4 temperature 6,007 K vs 4,010 K: DR4's fit looks wrong |
| Marathon (TTC-0009) | 3.13 | 3.135 (3.08-3.23) | 1.00 | 13.0 -> 13.0 | |
| Swing (TTC-0010, ruled out) | 1.17 | 1.174 (1.15-1.19) | 1.00 | | |
| Scorch (TTC-0011) | 1.29 | 1.311 (1.29-1.33) | 1.02 | 2.90 -> 2.95 | |
| Solo (TTC-0012) | 1.00 | 0.960 (0.95-0.97) | 0.96 | 8.5 -> 8.2 | |
| Pebble (TTC-0013) | 0.70 | 0.696 (0.68-0.71) | 0.99 | 1.64 -> 1.63 | |
| Shadow (TTC-0014) | 1.18 | 1.226 (1.20-1.25) | 1.04 | 4.6 -> 4.8 | |
| Blaze (TTC-0015) | 3.34 | 3.529 (3.45-3.64) | 1.06 | 18 -> 19 | |
| Coinflip (TTC-0017) | 2.22 | 2.057 (1.93-2.22) | 0.93 | 7.5 -> 6.9 | |
| Stray (TTC-0018, ruled out) | 1.76 | 1.771 (1.52-2.03) | 1.01 | | |
| Dusk (TTC-0021) | 2.34 | 2.521 (2.48-2.56) | 1.08 | 13.9 -> 15.0 | |
| Outpost (TTC-0022) | 0.84 | 0.813 (0.81-0.82) | 0.97 | 3.70 -> 3.58 | |
| Goliath (TTC-0023) | 1.22 | 1.404 (1.32-1.47) | 1.15 | 13.5 -> 15.5 | already on the case page (Gaia DR3: 1.41) |
| Sprint (TTC-0024) | 0.80 | 0.853 (0.84-0.87) | 1.07 | 9.7 -> 10.3 | |
| Whisper (TTC-0025) | 0.31 | 0.351 (0.34-0.38) | 1.13 | 0.77 -> 0.87 | red dwarf, 3,370 K |
| Outsize (TTC-0036, ruled out) | 1.39 | 1.505 (1.48-1.55) | 1.08 | 18 -> 19.5 | |
| Sidecar (TTC-0037) | 1.40 | 1.409 (1.39-1.43) | 1.01 | 9.2 -> 9.3 | |
| Mimic (TTC-0038, ruled out) | 1.50 | 1.535 (1.52-1.56) | 1.02 | 2.3 -> 2.35 | |
| Limbo (TTC-0039) | 1.38 | 1.468 (1.45-1.48) | 1.06 | 11.3 -> 12.0 | |
| Stutter (TTC-0040) | 0.73 | 0.767 (0.76-0.77) | 1.05 | 2.1 -> 2.2 | |
| Tremor (TTC-0041) | 1.86 | 1.894 (1.81-2.03) | 1.02 | 13.4 -> 13.6 | |

The other 19 cases (mostly multiple-star systems) quote no star size; their DR4 sizes are in `data/b6_result.csv`
for later use.

## Why no headline number changes

- **Red dwarfs (Ember, Whisper):** our sizes come from the Mann et al. (2015, 2019) relations, which are calibrated
  on red dwarfs measured directly with interferometers and are good to a few percent. FLAME is a general method;
  for Ember it could not even give a mass, a sign the star sits outside its model grid. The gap is worth showing,
  but DR4 is not the better number here.
- **Duet:** DR4's size rests on a temperature (6,007 K, from the hot-star model library) that contradicts the
  star's infrared brightness (a K7-type star at 36 parsecs) and the TESS catalogue (4,010 K). Not trusted.
- **Goliath:** the case page already shows both sizes (ours 1.22, Gaia's 1.41) and says the companion's size is
  uncertain by about that much. DR4's 1.40 agrees with DR3, which strengthens the case for Gaia's side; a refit of
  the star's size is a job for the Goliath case (it would raise the size from about 13.5 to about 15.5 Earth radii,
  still in the hot-Jupiter range). Suggested, not done here.
- **The rest** differ by less than 10%, or by less than DR4's own error range.

Nothing in this run moves a tier: a larger star makes a companion slightly bigger, but none of the 22 crosses a
line between planet-sized and star-sized.

## Limits

- Our own error bars were not used (not in `old.csv`), so the flag rule here is a looser stand-in for the
  frozen DR3 rule.
- FLAME uses the same Gaia distance and brightness as several of our own size estimates, so agreement is not a
  fully independent check.
- Temperatures were compared only where the case file gives one in a single place (Ember, Duet).

## Suggested test improvements

none
