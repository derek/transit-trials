# TIC 402710280.01: someone else's 36-day sub-Neptune candidate, tested

**Claim:** R. Vora (2026), "A 36.34-day Sub-Neptune Candidate Transiting the Nearby K Dwarf TIC 402710280", Zenodo, https://zenodo.org/records/23390317.

**Our verdict: Strong candidate (since 28 Nov 2026).** It passed every test we can run, and its false-positive score is under the 1.5% line. It is still a candidate: not confirmed, not validated.

We remeasured the star's brightness from the raw TESS images and found the author's four dips at the same times and depths. We also reproduced the half-hour timing wobble. NASA's QLP light curves for 2026, which came out after the paper, show the Sector 100 and 102 transits. The dip's shape fits a star of the density we measured from Gaia. There is no second eclipse and no shorter period, the pixels put the dip on the target, and it beats the upside-down noise test (53.3 vs 45.0). LEO-Vetter passes it. TRICERATOPS, run 20 times on 28 Nov 2026 with our corrected setup, gives a false-positive chance of 0.19% on average (range 0.002% to 0.47%), and essentially zero for a nearby star (raw: [`data/triceratops_20runs_2026-11-28.json`](data/triceratops_20runs_2026-11-28.json)). This assumes the dip is real and a typical target. Three earlier single runs (0.4-0.9%) are replaced.

What's still open: a star 3.1 arcseconds away (G = 16.2) is too close for TESS to separate. The author rules it out by the dip's shape, which we did not redo. A sharp image would close it. The next TESS transit is predicted for 19 February 2027 (Sector 114).

The full comparison with the author's numbers, every test and the caveats are in [`searches/TTS-0010/REPORT.md`](../../searches/TTS-0010/REPORT.md). Sources for each number: [`numbers.md`](../../searches/TTS-0010/numbers.md).
