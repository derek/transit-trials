# Blind Gaia DR4 expectations (written 28 Nov 2026)

Gaia DR4 comes out on 2 December 2026. This folder holds how the "What we expect to see" lines added on
28 Nov 2026 to 17 case pages were worked out, so each one can be checked against DR4 by someone who did
not write it. Nobody in the project has seen DR4. (Ledger line: Gaia focus A1.)

What was added (each case's `predictions:` block in `case.yaml`; numbers in `cases/TTC-NNNN/predictions/gaia_dr4.json`):

- **Planet candidates** (Duet, Marathon, Scorch, Solo, Pebble, Shadow, Blaze, Coinflip, Dusk, Outpost, Goliath,
  Sprint): Gaia DR4 should list *no* orbit at the dip's period (or twice it) with a speed swing as large as a
  companion star of 0.08 Suns would cause. A planet up to 13 Jupiter masses moves its star by at most 44
  micro-arcseconds (Solo, Outpost) and swings its speed by at most 2.6 km/s, below what Gaia can see. No orbit
  fits a planet but does not prove one.
- **Dimming during a dip** for the four candidates deep enough that one Gaia snapshot can see it (Blaze, Dusk,
  Goliath, Sprint; Solo's period is unknown so it is left out): the expected depth in Gaia's band and the
  per-snapshot noise. Which snapshots fall inside a dip is a separate job (Gaia focus A2,
  `discovery-gaia-dr4/n6_windows.csv` in the project files). The other candidates' dips (0.04% to 0.21%) are
  smaller than one snapshot's noise (0.10% to 0.22%), so no dimming forecast was made for them.
- **Eclipsing pairs and triples**: Graze and Stowaway (no third star; speed orbit at the eclipse period; for
  Stowaway, a 0.38-0.50 mag fade in eclipse), Jitter (the 18.3-day speed orbit again plus a non-single-star
  path), Sway (non-single-star path, RUWE far above 1.4), Mask (the 12.12-day speed orbit again).
  Graze, Stowaway, Jitter and Solo repeat what `discovery-gaia-dr4/companion_predictions.md` (project files)
  already said on 26 Nov; those carry `first_stated`.

Trinity: the 28 Nov note said no wobble prediction was possible, because the third star's light is not known well
enough to forecast a loop size. On 2 Dec 2026 (before the release) a weaker, checkable one was added as case P3: DR4
again lists an acceleration or long orbit for the star. Metronome, Carousel and Ember already had their Gaia
predictions. Older forecasts that a later one replaced are listed in [SUPERSEDED.md](SUPERSEDED.md).

## How the numbers were made

1. `g.py`: Gaia DR3 row for each star with `lc.gaia_for_tic` (DR2 to DR3 id mapping), saved as `gaia_dr3_rows.json`.
2. `pred.py`: for each planet candidate, the star's wobble `a * m / (M + m) * parallax` and edge-on circular
   speed swing for a 13 Jupiter-mass and a 0.08 solar-mass companion at the dip's period, and the
   per-snapshot noise estimated as `phot_g_mean_flux_error / flux * sqrt(phot_g_n_obs) / 3` (about nine CCD
   looks per snapshot; real variability inflates it, so it is on the cautious side). Gaia-band depth range =
   TESS depth plus or minus two error bars, widened 10% each way for Gaia's bluer band.
3. `write.py`, `write2.py`: write the case lines. The periods, depths and star masses each come from the
   case's own files, named in each line's `basis`.

Re-run: `python3 docs/gaia_dr4_expectations/pred.py docs/gaia_dr4_expectations/gaia_dr3_rows.json out.json`.
The `write*.py` scripts append to `case.yaml`, so don't re-run them on a case that already has these lines.
