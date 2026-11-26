# Process notes: checking someone else's claim (2026-11-26)

New or changed steps, for the process guide:

1. **Check the TOI list first, even for a fresh preprint.** TIC 4206066's claim (Zenodo, 25 Sep 2026) became TOI-7930.01/.02 six weeks later (6 Nov). Novelty is a moving target: quote the TOI list's `fetched_utc`.
2. **Look for newer TESS images than the pipelines have.** TESScut already had the first half of Sector 110 (BTJD 4345.5-4358.3) while no pipeline light curve existed. That gave a real forward test of both TIC 4206066 signals, made after the claim was written.
3. **Make an independent reduction.** Our own aperture photometry on 15x15 TESScut cutouts (`scripts/tcphot.py`) was a third opinion next to QLP and the author's. It exposed a QLP Sector 102 depth that is about 20% too shallow (1601 vs 1952 ppm), which reads as a QLP aperture/background issue, not a change in the star.
4. **Targeted null (new verdicts test `search.null_flip`).** For a single star, run the box search over the whole period range on the flipped light curve; the claimed period must beat the flipped maximum. TIC 402710280.01 does (53.3 vs 45.0); both TIC 4206066 signals narrowly do not (18.8 and 19.9 vs 21.5), which is weaker evidence than the claims suggest.
5. **Shorter-period aliases (new verdicts test `vet.period_alias`).** Measure the extra epochs predicted by P/2 to P/5 in covered data; all must be empty at > 5 sigma.
6. **Pixel host fit: break it down per sector.** TIC 4206066's 3.18 d dip preferred an 11" neighbour by dchi2 77, but all of it came from Sector 98 (+87), while fake dips put on that neighbour showed up mainly in Sectors 6 and 32. A per-sector table separates a one-sector systematic from a real off-target source. Report it as a fail by the rule anyway.
7. **Old plates (new verdicts test `archival.plates`)** need the star to have moved at least ~2x the plate seeing. TIC 402710280 moved only 2-3" since 1979: record "not informative", never "pass".
8. **TRICERATOPS and LEO-Vetter installs** on Python 3.13 followed `cases/TIC279475441/PROCESS_NOTES.md` (build fbpca and memoization from source; then pip install a few missing modules one at a time).
