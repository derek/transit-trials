# Process notes: batch re-vet of 8 undecided TOIs, 2026-11-26

Every new or changed process step, for merging into the transit-trial guide (Derek's standing rule).
Scripts: `scripts/` (generalised from the TOI-7871.01 re-vet; one script per test, each takes a TIC id).

## Choosing the batch
- Same filter as TOI-7871.01 (TFOPWG PC/APC, planet SNR > 25, >= 8 sectors, Tmag < 12.5, P < 30 d, zero ExoFOP follow-up):
  13 of 5,322 on the TOI list fetched 2026-11-26 02:34 UTC. Minus TOI-7871.01 = 12.
- Dropped 4: TOI-1190.01 and TOI-1351.01 (already flagged by TFOP: "APC/BEB due to TRES DT" and "APC/SB1" in the ExoFOP notes,
  even though the follow-up counts in the TOI table are 0 — **read the ExoFOP notes field, not just the counts**);
  TOI-7639.01 (appears in two papers found by ADS full-text: RAVEN 2026 and DTARPS-II 2024); TOI-7710.01 (206 ppm on a
  variable Tmag 9 star: vetting tests can't decide).

## New cheap gate, run first: Gaia DR3 orbit at the transit period
- Query `gaiadr3.nss_two_body_orbit` (ARI Heidelberg mirror; note it has no `mass_function` column: compute it from
  P, K, e). An SB1 orbit whose period matches the transit period means a star orbits the target on that orbit.
- It killed TOI-7761.01 in one query (Gaia SB1, P 26.668 ± 0.013 d vs 26.656 d, K 34.7 km/s, e 0.50; minimum companion 0.60 Msun).
  LEO-Vetter raised no flag on this eclipsing binary (grazing, no secondary seen), so this gate catches what the light-curve vetters can't.
- Would a false positive pass? Yes, most: only ~1 in 10 similar Gaia stars has any NSS solution, and SB1 solutions need G_RVS < 12.
  A missing orbit is not evidence for a planet.

## New cheap check: VSX periods at every n/m ratio
- The TOI/TCE ratio check was extended to VSX periods within 5'. TOI-7737.01 (6.168225 d) matches ASASSN-V J080212.26-491616.5
  (rotational variable, 6.1701 d, 0.03%) 238" away. Our pixel test puts the dip on the target, and the neighbour is outside every
  aperture, so we record it as an unexplained coincidence, not a cause.

## Changed: pixel test noise
- The per-pixel noise of the difference image is now measured empirically: the same difference image at 30 transit-free phases,
  its per-pixel standard deviation (floored at the white-noise value). With white-noise errors, a fake dip injected on the
  target of TOI-7900.01 and TOI-7552.01 came back "best fitted" by a faint star 19-62" away, i.e. **the go-green control
  failed**, which showed the error bars were too small. One sector (30) produced near-zero null scatter (noise ratio 0.02) and
  dominated the chi-square until the floor was added.
- Crowded fields (target's out-of-transit centroid > 10" from Gaia because a brighter star dominates the 5x5 box; TOI-7761.01,
  TOI-7737.01): positions come from the WCS instead of the light centroid, and injections are placed at the WCS position too.
  Before this fix the target-injection control was placed on the light centroid ~27" away and (correctly) recovered there.

## Changed: secondary-eclipse scan
- Besides phase 0.5, scan phases 0.1-0.9 (an eccentric binary can put the secondary anywhere) and compare the best value with the
  same scan's most negative value (an upside-down null of the same scan).

## Notes
- The ESA archive (astroquery Gaia) was "down for maintenance" during TRICERATOPS runs; check the log for that page.
- LEO-Vetter injections (go-red) were run on two stars only (TOI-7766.01, TOI-7900.01) to save time; TOI-7871.01's run already
  did all five. LEO on all 8 for the real signal.
- Run 3's K-dwarf search (verdicts table) had TOI-7552.01's star at P = 6.585 d (half the TOI period), failing its dip/bump cutoff.
  The half-period is ruled out here: no dip at phase 0.5 (QLP -101 ± 65 ppm; SPOC 57 ± 57 ppm).

## Changed: pixel host fit (v3, `scripts/s_host.py`, runs on the saved difference-image stacks)
- Each host model is one PSF at a Gaia star's position **plus a background plane** (constant, x, y) per sector, fitted to
  pixels within 4 px (84") of the target only; each sector's chi-square is divided by the best model's reduced chi-square
  (floored at 1). The "no dip" reference is the plane alone.
- Why: in sector 32 of TIC 177037840 the fake-dip times fell on a scattered-light jump (+1.25% of the peak pixel, spread
  over the whole cutout). The old "no dip" model (a mean of data/error) could not absorb it, so the detection statistic
  read 60,000 instead of ~10, and gradients at the image edges decided which faint star "hosted" the dip.
- Also found: in 8 of 16 sectors of that star the null-phase noise was 10-100 times the white noise (scattered light), so
  those sectors carry almost no weight. That is the honest result: they can't localise a 500 ppm dip.
- **Rule: a pixel-host "pass" needs both controls to work** (a fake dip on the target comes back on the target, best by
  dchi2 > 9 over every other star; a fake dip on a neighbour comes back on that neighbour). If the target control fails,
  the test is `unmeasured` (not enough power), whatever the real run says.

## New: a single sector can dominate the pixel host fit
- TOI-7673.01: with all 10 sectors the best "host" was a G 16.9 star 14" away (target worse by Δχ² 33), but sector 66 alone
  gave 71 of the 131 units of detection. Without it the target was best by Δχ² 21. `s_host.py` now takes `HOST_EXCLUDE=66`
  (writes `host3_<tag>_ex66.json`). **Check `per_sector_det` before trusting a host-fit result**, as the external-claims
  thread found for TOI-7930.02 (sector 98).

## New: the dip's length can exclude a neighbour the pixels can't
- `s_hosts.py` profiles the transit fit over host density. For TOI-7673.01 (a 14-hour dip at 27.5 days) the shape allows
  only 0.016-0.10 g/cc, so only a giant can host it. The unexcluded 14" neighbour has Gaia parallax 0.553 mas, i.e.
  absolute G 5.6: a dwarf, so it can't host the dip (unless the orbit is very eccentric). The same profile shows that no
  bound dwarf companion can host the dips of TOI-7766.01, 7737.01 and 7673.01 (Δχ² > 100).
- Would a false positive pass? A blend on another *giant* would; a blend on a dwarf would not.

## New: neighbour light curves (`s_nbrlc.py`)
- For every Gaia star within 120" bright enough to cause the dip, look up its TIC id and any QLP/SPOC light curve, and
  measure the depth at the TOI's times. It needs at least depth × F_target / F_neighbour if it is the source.
- Caveat found: within ~1.5 TESS pixels the neighbour's aperture contains the target's light, so a target dip leaks in.
  TOI-7737.01's G 12.4 neighbour 28" away shows 1,715 ± 155 ppm (1,922 needed) although the pixel fit excludes it by Δχ² 118.
  Use this test only for neighbours more than ~2 pixels (40") away, where it is clean (TOI-7552.01: −42 ± 134 vs 1,784).

## Applied: the two Gaia gates validated on settled TOIs (vetting_gates_v1, merged during this run)
- Gaia EB neighbour: no matches for any of the 8. Gaia RV epoch scatter: fails TOI-7761.01 (17.2 km/s), the same star the
  Gaia orbit caught; passes 7552, 7900, 7673; unmeasured for the other 4 (too faint or hot for Gaia's RV spectrometer).

## FPP after removing excluded scenarios (`fpp_adjusted.json` per case)
- TRICERATOPS scenario probabilities are renormalised after dropping the scenarios a measured test excludes: EB and EBx2P
  when the egg-shape or Gaia RV test excludes a stellar companion on the target, NTP/NEB/NEBx2P when the pixel test passes
  with both controls and no bright-enough neighbour is left. Nothing is dropped on an unmeasured test.
- TOI-7737.01's FPP varied 0.38-0.71 between seeds: report the range, never one seed.

## Shared toolkit
- `tools/transit/` (PR #20) and the site update (PR #21) merged during this run, after the light-curve work was done, so this batch
  used the generalised TOI-7871 scripts. Only the validated Gaia gates (`tools/vetting_gates.py`) were applied from main.
