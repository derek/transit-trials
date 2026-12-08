# TTS-0259: Radial-velocity check of the Swarm catalogue (do the velocities show the companions, and are the pairs bound?)

**Result: Gaia's own per-visit radial velocities show 36 of the 62 testable companion periods, and they make the "bound" verdict less firm, not firmer. SWM-039 stays on the list but its 3D speed test is now unsettled, and SWM-012 drops to doubtful.** Every group stays an Unconfirmed signal.

## Item 1: do the velocities show each companion?
We read Gaia DR4's per-visit radial velocities (bulk files `Spectroscopy/RvsEpochParametersSingle`) for all 100 catalogue stars plus the two original systems (Swarm and the GitHub pair), and fitted a sinusoid at each listed period, against 2,000 shuffled copies (rules written before the results, in `scripts/s02_fit.py`).
- 76 of 102 stars have 12 or more valid visits; 26 do not (no rows, or too few) and are **unmeasured**, including Swarm's two stars.
- Of 83 listed companion periods: 36 seen (p up to 0.01), 6 weak, 20 not seen, 21 unmeasured (period longer than the velocity span, or no data).
- **SWM-039 star A: the 4.12-day companion is seen** (p 0.001, velocity swing 6.9 km/s) in our own fit, the gap I flagged. One caveat: a blind scan peaks at 12.2 days (p 0.005), roughly three times that, so the 4.12 days is consistent, not proven.
- **SWM-039 star B's 875-day orbit is not seen** (swing 1.7 km/s, p 0.2). That is expected for an orbit found from positions, so it is not a refutation, but it is also no support.
- **The GitHub pair (SWM-009) gains a companion**: star A's possible 15.06-day companion is seen (p 0.0005), as are its 1,394-day and star B's 307-day orbits, so the solid count rises from 4 to 5.
- Seven groups gain a solid body this way (SWM-002, 009, 011, 023, 031, 042, 049). A solid companion that is not seen stays solid and is flagged in the table.

## Item 2: the line-of-sight half of the 3D speed test
We refit each star's systemic velocity from the per-visit velocities (orbit removed where item 1 saw it), and allowed for the neighbour's light blending the two stars' velocities together in the visits Gaia had to deblend (the true gap is at least the measured one and at most measured / (1 - f_A - f_B); rules in `scripts/s03_los.py`).
- Of 50 groups: 14 not bound, 14 unsettled, **0 firmly bound**, 22 unmeasured (a star has too few velocity visits).
- **SWM-039: unsettled.** Our line-of-sight gap is 1.9 km/s with an error of about 1.1, against Gaia's own 0.7; the 3D gap lies between 1.0 and 3.6 km/s and the escape speed is 1.5. The earlier "pass" does not hold up as a pass.
- **SWM-012 drops from Holds to Doubtful** (3D gap at least 2.2 against an escape speed of 1.3).
- **The GitHub pair moves from fail to unsettled**: our gap is 2.7 km/s, not Gaia's 4.5; the 3D gap is at least 3.0 against 3.1, and half of each star's visits were deblended, so no upper limit can be set.
- SWM-002, 033 and 049 stay not bound; SWM-029, 035, 038, 045 and others stay "Holds, 3D unsettled".
- Grade counts now: 3 Holds, 9 Holds with 3D unsettled, 20 Doubtful (one new), 18 Not settled; table in `data/swarm_catalog_v2.csv`.

## Things to know
- The neighbour's-light correction is crude: it uses the fraction of deblended visits, not a spectrum-level removal (Gaia published none). It widens the range, it does not pin it.
- Radial velocities cover about 1,900 days, so periods longer than that cannot be seen (marked unmeasured, not failed).
- The velocity table assumes each star is single; stars with a strong short orbit have large scatter, which is why some errors are large.
- Nothing here is tuned to one star. Grading and counting rules are in `scripts/s04_regrade.py`.

## What is here
`scripts/s01_fetch.py` (bulk read, 102 stars), `s02_fit.py`, `s03_los.py`, `s04_regrade.py`; `data/rv/` (per-visit velocities), `data/rv_fits.json`, `data/los_recheck.json`, `data/swarm_catalog_v2.csv`. Catalogue and method: [TTS-0258](../TTS-0258/SWARM_METHOD.md). Write-up by Claude (Sonnet 5.5).

## Suggested test improvements
- Remove the neighbour's light at the spectrum level (needs Gaia's RVS spectra) instead of the deblended-fraction bound.
- Pre-declare an alias check when the blind scan disagrees with the listed period, as for SWM-039 A.
- Use a 3D test that accepts a range and says "unsettled" by design, so a bound verdict needs measured error bars.
- Ask Gaia's team for the per-visit deblending flags; the epoch table here has none.

Hunch: none this run.
