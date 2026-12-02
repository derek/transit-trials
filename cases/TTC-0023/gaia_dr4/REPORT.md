# Goliath (TTC-0023, TIC 93622019) against Gaia DR4, 2 Dec 2026

**Result: Gaia's own snapshots see Goliath's dip, deeper than TESS measured it, and Gaia finds no companion star.**

- DR4 source 5345417757181174144 (same number as DR3).
- **Frozen test N6 (snapshot dip): pass.** 7 snapshots fall surely inside a predicted dip; all 7 are dimmer, on average by
  1.31 ± 0.02% (58.6 times the out-of-dip scatter of 0.057%). TESS depth 1.08%; our forecast range 0.93 to 1.23%,
  so that prediction is *missed* on the high side. A likely reason (not checked): neighbour stars' light diluting the
  TESS dip. Gaia DR4's own transit table (`vari_planetary_transit`) independently lists the star: period 2.123864 d,
  depth 12.55 mmag (about 1.15%), 33 transits.
- **Astrometry:** RUWE 1.012; no orbit or other non-single-star solution. No sign of a wider companion.
- **Velocities:** no dated velocities could be fetched (no epoch-RV retrieval found). The summary table
  (`all_source_rvs`): 48 measurements, scatter 5.95 km/s against 4.29 km/s mean error. Simulating a 2.124-day swing
  in that noise caps it at about 7.7 km/s (95%). A companion star (0.08 Sun-mass, swing 11.2 km/s) is ruled out;
  a brown dwarf or giant planet (1.8 up to ~7.7 km/s) is not.
- Verdict unchanged (Vetted). Zenodo: a v1.1 is optional; the Gaia dip is a nice independent check, but nothing in
  the archived claim changes.

Files here (copied from the project files): `goliath_n6.json`, `rvstats.csv`, `t_*.csv`, `epoch_photometry_dr4.csv`,
scripts in `scripts/` (`n6.py`, `q.sh`, `fetch.sh`). Verdict rows: run `2026-12-02_gaia-dr4-case-checks_4b8fa1`.
