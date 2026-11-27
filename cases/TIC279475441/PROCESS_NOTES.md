# Process notes: re-vetting an undecided TOI (TOI-7871.01), 2026-11-26

Every new or changed process step, for merging into the transit-trial guide (Derek's standing rule).

## New: choosing an undecided TOI to re-vet
- Start from the ExoFOP TOI list (lccache `toi_table()`, quote `fetched_utc`). "Undecided" means TFOPWG disposition PC or APC.
- Keep targets where vetting tests can decide: SNR > 25, ≥ 8 sectors, Tmag < 12.5, P < 30 d, and **zero** follow-up observations on ExoFOP (time-series, spectroscopy and imaging counts all 0), so we are not duplicating TFOP work. 13 of 5,322 passed on 2026-11-26.
- Prefer candidates with a checkable red flag, such as a duration that doesn't fit the star or a high Gaia RUWE. Check the ExoFOP target JSON (`target.php?id=<TIC>&json`) for notes, and run an ADS full-text search on the TOI and TIC names.
- Check `vd.explain(tic)` first.

## New gate: ellipsoidal variation (egg-shape test)
- Why: on a grazing or short-duration candidate, the size is unconstrained, so "is it a star on the target?" has to be answered another way. A companion of mass Mc stretches the host star. The brightness then varies at P/2 with amplitude A ≈ 1.2 (Mc/M*)(R*/a)³: about 1,000 ppm for 0.08 Msun at this orbit, and ~13 ppm per Jupiter mass.
- How (`scripts/ellip.py`): use **undetrended** flux (PDCSAP, and QLP raw SAP as a cross-check), with transits masked. Fit a cubic baseline per orbit segment plus cos/sin of 2πφ and 4πφ. Get the errors from a jackknife over sectors. A running-median detrend would erase a 1.3-day wiggle, so don't detrend first.
- Go red: inject a 200 ppm wiggle and recover it (204 and 219 ppm here). Gate logic and go-red tests: `scripts/companion_gates.py`, `tests/test_case_tic279475441_gates.py`.
- Limit: it only tests companions orbiting the **target**. A blended pair elsewhere passes it.

## New supporting gate: Gaia RV scatter
- For Gaia rv_method_used = 1, radial_velocity_error = sqrt(π/2N) × std(epoch RVs). So the epoch scatter follows from two catalogue columns.
- A companion with semi-amplitude K, sampled at N random phases, must not produce more scatter than that. This is conservative because noise is ignored.
- Here: std 6.2 km/s, which excludes > 0.11 Msun on the target.

## Changed: companion-host test
- This run used `scripts/hosts.py`. It profiles χ² over a grid of fixed host densities, then refits for bound dwarf companions of 0.1-1.2 Msun, including their dilution.
- Report the range of densities allowed, not just one comparison. Here the shape allowed 0.04-10 g/cm³, so it was uninformative.

## Changed: TRICERATOPS
- Patch 2 needed a fix: `Table.read(io.StringIO(text))` fails with "read() should return bytes". Pass the text directly: `Table.read(text, format='ascii.csv')`. Without the fix, TRICERATOPS silently skips all background scenarios and still prints an FPP. **Check the log for "No field-star population available"** and treat that FPP as unmeasured.
- TESScut inside TRICERATOPS can time out for a sector, which leaves `T.pix_coords` short. Build apertures over the sectors actually returned.
- Report three seeds, and report the FPP after removing the scenarios our own tests exclude. Here those were EB, EBx2P, PEB and PEBx2P (ellipsoidal and RV tests) and NTP, NEB and NEBx2P (pixels).
- Re-apply with `scripts/patch_triceratops.py`.

## Changed: installing TRICERATOPS / LEO-Vetter on Python 3.13
- `pip install --require-hashes -r requirements.lock` first. If it fails on pyparsing (a Debian install), run `pip install --ignore-installed pyparsing==3.1.1`.
- fbpca and memoization: `pip download --no-binary :all:`, then `python3 setup.py build`, then copy `build/lib*` into site-packages.
- Then `pip install --no-deps triceratops leo-vetter lightkurve`, plus pytransit, mechanicalsoup, uncertainties, scikit-learn, pyrr and lmfit.

## Notes
- The ESA Gaia archive was still offline. Use the ARI Heidelberg TAP (`gaia.ari.uni-heidelberg.de/tap/sync`; `POINT('ICRS',ra,dec)` needs the 'ICRS' argument there). An all-sky peer query timed out; a 7° cone worked (842 peers).
- `lc.gaia_cone()`'s first positional argument is `tic`: call it with `ra=`, `dec=` and `radius_arcsec=` keywords.
- The SPOC TCE parquet has no `fetched_utc` in its attrs.
- LEO-Vetter go-red injections placed away from the real dip (V-shape, oversized eclipse) get flagged partly because the real dip then sits at the wrong phase. Inject on a light curve with the real transits masked if you want a clean test.
- Pixel test: drop sectors whose out-of-transit target fit lands more than 10" from Gaia (sector 65 here).
