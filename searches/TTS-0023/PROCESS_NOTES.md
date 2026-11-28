# Process notes: adversarial pass on the strongest survivors, 2026-11-26

Every new or changed process step, for merging into the guide (Derek's standing rule).
Scripts are in `scripts/`, raw outputs in `data/`. Nothing here is a frozen gate yet (see the last section).

## New check: aperture-size test (`scripts/apdepth.py`, calibration `scripts/apcal.py`)
- Own photometry on the TESScut images. For each sector: subtract a per-cadence background (median of the faintest quarter of
  the pixels), put soft-edged circles of radius 1, 1.5, 2.5, 3.5 and 4.5 pixels on the target (position from Gaia with proper
  motion, re-centred on the star's light), detrend each circle's light curve with a running median that skips the transits,
  and measure the missing light (out of transit minus in transit, electrons per second).
- Two numbers come out. **Concentration** = missing light inside 1 px divided by that inside 2.5 px. **Neighbour circle** =
  missing light in a 1.5 px circle centred on a suspect neighbour.
- Go-red control, as the runbook asks: a fake dip of the same size is planted on the target and 0.67, 1, 2 and 3 px away, at
  transit-free phases, and measured the same way. On target the concentration comes out at 0.47; 1 px away 0.32; 2 px 0.12;
  3 px about 0.03. So the test does fail when the source is off the target.
- Blank cut-outs (TESScut returned all zeros for 5 of TOI-7552.01's 32 sectors) are skipped and listed as unmeasured, never
  counted as agreement.
- What it adds over the existing pixel fit: it uses every sector (the earlier host fit for TOI-7552.01 used 13) and it answers
  the direct question "is light missing at the neighbour's position?".

## Changed twice during the run: how sectors are combined, and how errors are set
- First version: inverse-variance mean over sectors with white-noise errors. Sectors with blank cut-outs had near-zero scatter
  and swamped the mean. Fixed with the blank-cut-out guard.
- Second problem, found by the null phases: at phase 0.1 of TOI-7552.01, Sector 4 gave a 262 e/s "dip" (its known instrument
  anomaly) and dragged the mean to 2.2 e/s, nearly the size of the real transit. Fixed: sectors more than 6 robust sigma from
  the sector median are dropped before averaging.
- White-noise error bars are too small for pixel-level measurements (the TOI re-vet batch found the same). Error bars quoted in
  the report are the scatter of the same measurement at transit-free phases. **Rule: quote null-phase scatter, not white noise,
  for any pixel-level number.**

## New check: other telescopes' archives
- **ZTF** (IRSA light-curve service, no login) reaches declination about -28° and separates stars 2" apart. It settled which
  star hosts TIC 64143368's eclipses. Near its bright limit (about magnitude 12) many points carry quality flags; the eclipse
  shows in flagged and unflagged points alike.
- **DECam epochs** (NOIRLab Source Catalog DR2, `nsc_dr2.meas` through the Data Lab TAP service): per-exposure photometry for
  the far south. Convert MJD to BJD before folding. For TIC 38699429 no exposure fell in a transit: recorded as unmeasured.
- **ASAS-SN Sky Patrol**: the Python client needs port 9006, which this sandbox blocks. Unmeasured.

## New check: "known by position, not by name"
- SIMBAD cone (3 arcminutes) plus its reference list, ADS full-text search on every name of the star, and a VSX cone. The point
  is to catch a signal already published under a neighbour's name, and spectra or images taken for other reasons.
- SIMBAD's Strasbourg hosts returned 404; the **Harvard mirror** (`simbad.harvard.edu/simbad/sim-tap/sync`) works. That closed
  the "SIMBAD unreachable" gap on TIC 193980106. In SIMBAD's ADQL, `ORDER BY` on a joined column fails; sort afterwards.
- It turned up useful context for TIC 300560295: a SOAR speckle image (ExoFOP), and GALAH, APOGEE and TESS-HERMES spectra.
- ExoFOP's per-target JSON (`target.php?id=<TIC>&json`) lists imaging and spectroscopy rows that the TOI table's counts do not.

## Tried and dropped: Gaia brightness scatter as an eclipse detector
- Idea: Gaia does not publish epoch photometry for most stars, but the error on its mean brightness grows when a star varies
  (proxy = sqrt(N) x flux error / flux). Gaia separates stars 1" apart, so the proxy could say which star in a blend eclipses.
- It failed its own check. TIC 64143368 has 0.44 mag eclipses (ZTF) yet a proxy of only 0.007, against 0.003-0.006 for our
  non-eclipsing targets, where the simple estimate predicted about 0.07. The calibration query against Gaia's own eclipsing-binary
  table timed out on the mirror, so the proxy has no measured power. **Not used for any verdict.** Left in `scripts/proxycal.py`
  for anyone who wants to finish the calibration.

## Arithmetic worth doing first: how deep would the neighbour's eclipse have to be?
- The existing faint-neighbour limit asks "is it bright enough at all (under 100%)?". Asking "is the needed eclipse physically
  ordinary?" is sharper: two main-sequence stars cannot dim their combined light by more than 50%. TIC 402710280's 2" neighbour
  would need 74%.

## Not a gate yet
- `apdepth.py` lives in this search folder, not in `tools/transit/`. Moving it into the toolkit as a gate is a testing-flow
  change: it needs a frozen cutoff from a null run, a test in `tests/`, and the deep scorecard. Proposed as follow-up work.
- The verdicts table has four new test names (`pixel.aperture_growth`, `pixel.neighbour_aperture`, `archival.ground_survey`,
  `imaging.high_res`); rows from this pass are `info` unless an existing cutoff applies.
