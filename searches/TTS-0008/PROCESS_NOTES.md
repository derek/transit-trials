# Process notes: white-dwarf transit search (2026-11-26)

Every step and every process change, so it can be merged into the transit-trial guide.
Model for all steps: claude-opus-5-5.

## Sample
1. **Catalogue:** Gentile Fusillo et al. 2021 Gaia EDR3 white dwarfs (VizieR J/MNRAS/508/3877),
   Pwd > 0.75, G < 18.5 → 41,018. VizieR CDS (Strasbourg) returned HTTP 502; the Harvard mirror
   `vizier.cfa.harvard.edu` works. SIMBAD also: `simbad.harvard.edu/simbad/sim-tap`.
2. **Which white dwarfs have 2-min / 20-s data:** the TESS per-sector target lists
   (`tess.mit.edu/public/target_lists/2m/all_targets_SNNN_v1.txt` and `.../20s/all_targets_20s_SNNN_v1.txt`, S1-S100).
   No TESScut footprint look-ups needed, and the sector list goes straight into `lc.lightcurve(..., sectors=...)`.
3. **New lesson (positions):** the target-list positions are mostly at the **Gaia epoch (2015.5/2016)**, not J2000.
   Matching only J2000 positions lost high-proper-motion white dwarfs, including WD 1856+534 (4.2" off).
   Match both epochs and keep the closer (3" radius): 26,953 white dwarfs matched instead of 23,880.
4. **TIC sanity check:** drop matches where TIC Tmag differs from Gaia G by > 1 mag (142; the TIC row is a different star).
5. **Brightness cut G < 17** (6,045 stars, 6,041 with files): fainter stars have > 20-40% scatter per 2-min point.
   A 2026 paper (Cavalier et al., arXiv:2606.03850) searched ~37,000 Gaia white dwarfs with 2-min data, including
   fainter ones, for minute-long eclipses; 9 of its 10 new systems are fainter than G = 17.

## Data
6. All light curves through `lccache` (`spoc2min`), 26,307 sectors, ~15 GB on local disk; 0 archive errors.
   20-s data were not used in the search (the 2-min files of 20-s targets are the co-added version).

## Search (scripts/s03_search.py, ffa.py, wdsearch.py)
7. Per sector: PDCSAP, QUALITY == 0, normalise, 6-hour running median, clip points > 4σ **upward** only
   (dips of a white-dwarf transit are 10-100% deep and would be clipped by a two-sided clip).
8. **Each point capped at ±8σ** before the periodic search (both signs, real and null alike). Without it,
   single glitches dominated long periods (null score 480 on WD 1856's own data).
9. **Speed lesson:** a plain box search on unbinned 2-min data took 4-17 s per sector (×26k sectors ×2 for the null).
   The **fast folding algorithm** (`pip install riptide-ffa`, v0.2.7; Morello et al. 2020) does the same job in
   0.1 s per sector. Run it one period octave at a time with phase bins of 2 min (native) or half the shortest
   physical transit (`max(2, 2.8 P^(1/3))` min), so short transits are never smeared. Periods 0.18-4 d
   (0.18 d ≈ the tidal-disruption limit; WD 1145+017's debris orbits at 0.1875 d).
10. Sectors combined semi-coherently: each sector's S/N spectrum interpolated onto one log-period grid, S/N²
    summed. **Score (SDE) = (sum − running median) / running MAD** (window ~11% in period); a global median
    let long-period noise win. Peaks within the grid's 1% ends are ignored.
11. **riptide crash:** short sectors made an octave empty and `ffa_search` raised IndexError, killing the
    whole worker pool. Skip octaves longer than span/3.2.
12. Single dips: boxes of 2-64 min, SES = depth/σ renormalised by the scatter of all boxes of that length in
    that sector. Physical gates: depth ≤ 120% (deeper dips come from sectors whose median flux is ~0) and ≥ 2 points.

## Null (upside-down) run and thresholds
13. Identical pipeline on flux → 2 − flux. Flares become dips in the null, so the null is conservative.
14. **Pulsating white dwarfs (ZZ Cetis) and other sinusoids** give huge scores in both orientations
    (null max 534 before gates). The dip/bump ratio gate (real power / upside-down power at the same period)
    removes them: null peaks have a ratio of ~1.8 (median), real eclipses 3.7-480.
15. Gates applied identically to real and null peaks, cheapest first (scripts/wdgates.py, s07_gates_apply.py):
    - W1 box length between the shortest planet transit for that period and 60 min
    - W0r dip/bump ratio > 3
    - W2 at least 2 sectors and no sector > 60% of the summed signal (one sector = unmeasured = can't pass)
    - W0 SDE > null maximum after W1-W2 = **106.52** (155 null peaks passed W1-W2)
16. Every gate fails on purpose in tests/test_wdgates.py (8 tests incl. a mutation canary); missing/NaN input
    is never a pass.

## Results
17. 9 real stars passed: all explained (see README). 7 by catalogue look-ups (SIMBAD, VSX, TOI list, the 2026
    paper), 2 by a TESScut difference image (scripts/s08_pix.py): the light goes missing 22" and 28" from the
    white dwarf, on a Gaia star 0.3" and 1.1" from the dimming centroid.
18. **Physics check that kills "planets" around white dwarfs:** eclipse length. At P = 8 h a Jupiter-sized
    body crosses a white dwarf in ~10 min; a 20-min eclipse needs a ~0.2 Rsun body (an M dwarf), and 40+ min
    or a secondary eclipse means a normal star (usually a neighbour).
19. Low CROWDSAP (target is only 3-15% of the aperture light) was present in all four blended cases. PDCSAP
    divides the dip by CROWDSAP, so a 1% dip on a neighbour looks like a 10-40% dip on the white dwarf.
20. Single dips: real maximum SES 91.8 vs null maximum 312; 9 real vs 33 null events above 50. No excess,
    so no asteroid look-ups were needed (none passed).

## Completeness (injection-recovery, scripts/s05_inject.py)
21. 600 fake transits (exposure-integrated boxes, Nauenberg white-dwarf radius from the catalogue mass,
    b uniform 0-0.8) multiplied into real PDCSAP light curves, then the full search, null comparison and gates.
    Recovered: 9% (0.5 Re), 17% (0.8), 53% (1.2), 59% (2), 68% (4), 64% (11 Re). Found by the search before
    gates: 30%, 78%, 94%, 99%, 100%, 97%.
22. **The sector-consistency gate W2 is the biggest loss** (132 of 600): 16% of stars have one sector, and
    stars with one much better sector fail the 60% rule. A fix for next time: split one sector into its two
    orbits instead of requiring two sectors.

## Verdicts table
23. Run ids `2026-11-26_white-dwarfs-gf21-g17-2min_40a89d` (real) and `..._a2d620` (inverted); sample
    `white-dwarfs-gf21-g17-2min`, threshold_version `wd-gates-v1`. Per star: search.screened, the first failed
    gate of its best peak (or the gate rows + search.sde), search.ses; the 9 survivors also novelty/pixel + verdict.
