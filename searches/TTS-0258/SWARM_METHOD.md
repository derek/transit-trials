# The Swarm Method

**In one line:** find stars that are in a solved Gaia orbit *and* sit beside another star that is too, prove the pair belongs together, refit the orbits ourselves, and count the bodies. Named after Swarm (case [TTC-0043](../../cases/TTC-0043/REPORT.md)), the first system found this way. Everything here is a lead, not a find: every group is an **Unconfirmed signal** until the checks at the end of this file are done. This file is the method, the catalogue of the 50 groups found so far, and what each star count means.

## The method in seven steps
1. **Start list.** Every star in Gaia DR4's orbit tables (`nss_multiple_orbits`, 16,681 stars; `nss_two_body_orbit`, 5.67 million). Each already hides at least one companion.
2. **Pair them.** A neighbour within 30 arcsec (TTS-0251) or 150 arcsec (TTS-0254) whose distance agrees within 15% and whose sideways speed differs by less than a limit (5 km/s within 30 arcsec; 3 times the escape speed, capped at 5 and floored at 1 km/s, out to 150 arcsec).
3. **Control.** Repeat the identical pairing with every first-star position shifted by 0.25 to 2 degrees (12 skies). Real pairs found: 186 (30 arcsec ring) and 228 (150 arcsec ring). Controls: 0.4 pairs per sky on average (30 arcsec ring) and 3.2 per sky (150 arcsec ring; 2.8 of those farther than 30 arcsec, against 38 real ones). Controls get the same function, so chance is what is left over.
4. **Our own refit.** For each star, read Gaia's per-visit positions from ESA's bulk files and fit an orbit from scratch (never starting from Gaia's solution), then redo the whole fit on 60 shuffled copies of the data. An orbit counts only if it beats every shuffled copy and closes inside the data (period under 1.5 times the 1,860-day span, eccentricity under 0.95). Otherwise it is labelled "trend only". That last rule was added after one star (Gaia 1136299607511249920) ran off to a 281,000-day orbit; it is flagged as motivated by that star and applies to all.
5. **Cheap pair tests** (written before the results): separation at least 2.5 arcsec, distance within 3 sigma, sideways speed below escape speed, line-of-sight speed too when both stars have one (the 3D test), and under half of each star's velocity visits needing the neighbour's light removed.
6. **Prior art, last.** Washington Double Star catalogue, Tokovinin's Multiple Star Catalog, El-Badry's wide binaries, SB9 and SIMBAD. *Correction (8 Dec 2026, [TTS-0262](../TTS-0262/README.md)): the first version said all 50 are on none of the four lists; that figure came from the 30 arcsec run (TTS-0251), not from this catalogue. Checked now, 8 of the 50 have a WDS or El-Badry entry within the search radius (SWM-002, 006, 020, 021, 024, 031 on WDS; SWM-017, 044 in El-Badry); 42 are on none of the four. MSC and SB9 list none.*
7. **Count.** The star-count rules below.

## How the star count is made
- Every Gaia source counts as **1 star**.
- Every distinct orbit around it adds **1 body**. It is **solid** if our own refit recovered an orbit of that period, or Gaia's solution for it has significance 20 or more (flagged "Gaia only" when we could not refit it). It is **possible** if Gaia lists it but neither holds, or if our period and Gaia's disagree by more than 15%.
- Two Gaia rows with periods within 15% are the same orbit. A trend row (Gaia's "acceleration" or "jerk") is the bend of a longer orbit, so it is dropped when the star has any orbit row, and counts as one possible body when it is the star's only row. That last rule was added after the first run, motivated by SWM-002, whose single long orbit showed up as three rows. The CSV keeps the old count as `stars_possible_unmerged`.
- Companions Gaia puts under 0.08 Suns at the upper limit are flagged: they may be brown dwarfs. All counts are **bodies found by wobble and velocity, not stars seen in images**.

## The Swarm catalogue (50 groups)
IDs are this project's own numbers (`SWM-NNN`, in order of the first Gaia id), not an official catalogue. Each group is two Gaia sources side by side. **Counts show solid / possible.** The first 13 rows pass every cheap test we could run and have both stars refit.

Refit of the 100 stars: 59 orbits recovered, 28 trend only, 2 nothing beyond a straight line, 11 not measured because Gaia published no per-visit positions (these are *unmeasured*, not passes or fails). Group grades: 13 hold in the cheap tests, 19 are doubtful, 18 are not settled.

| ID | Gaia DR4 sources | Stars (solid / possible) | Separation (arcsec) | Distance (pc) | Grade |
|---|---|---|---|---|---|
| SWM-012 | 278601785327428480 + 278601888406641408 | 4 / 5 | 20.88 | 195.3 | Holds in the cheap tests |
| SWM-025 | 4471050479718155904 + 4471050479718159232 | 4 / 5 | 23.41 | 101.1 | Holds in the cheap tests |
| SWM-029 | 4978130467754999168 + 4978130467754999040 | 4 / 5 | 7.25 | 133.2 | Holds in the cheap tests |
| SWM-045 | 6392803428457142656 + 6392804150011649408 | 4 / 5 | 27.05 | 178.1 | Holds in the cheap tests |
| SWM-004 | 1312130242850029184 + 1312130242850029440 | 4 / 4 | 27.8 | 115.2 | Holds in the cheap tests |
| SWM-006 | 1961681064973136384 + 1961681064973138176 | 4 / 4 | 21.44 | 54.0 | Holds in the cheap tests (a companion may be a brown dwarf) |
| SWM-008 | 2352051806437359744 + 2352051810733178752 | 4 / 4 | 9.62 | 434.3 | Holds in the cheap tests |
| SWM-015 | 3248342177520281984 + 3248342216175515264 | 4 / 4 | 21.1 | 180.2 | Holds in the cheap tests |
| SWM-017 | 3468255463832341888 + 3468255463832341632 | 4 / 4 | 26.24 | 128.2 | Holds in the cheap tests |
| SWM-035 | 5708089326834934656 + 5708089331130238208 | 4 / 4 | 7.25 | 103.9 | Holds in the cheap tests |
| SWM-038 | 5958841818358823424 + 5958841822711026560 | 4 / 4 | 4.02 | 120.3 | Holds in the cheap tests |
| SWM-039 | 5982440400244611328 + 5982440503323830784 | 4 / 4 | 19.66 | 134.0 | Holds in the cheap tests |
| SWM-043 | 6234029517006592512 + 6234029517006594048 | 4 / 4 | 13.53 | 177.2 | Holds in the cheap tests |
| SWM-002 | 1114978702659123328 + 1114978698362637312 | 4 / 6 | 15.1 | 142.9 | Doubtful: bound_3d |
| SWM-009 | 2499706292378631040 + 2499706288084200832 | 4 / 5 | 3.45 | 130.5 | Doubtful: bound_3d, velocity_clean |
| SWM-034 | 5516612061226065280 + 5516612061226066560 | 4 / 5 | 12.21 | 1309.2 | Doubtful: same_distance, bound_sideways |
| SWM-049 | 814505470690342016 + 814505470688889600 | 4 / 5 | 11.07 | 197.7 | Doubtful: bound_3d |
| SWM-005 | 1766383056567927296 + 1766383060863685376 | 4 / 4 | n/a | n/a | Not settled |
| SWM-018 | 3543504944422004608 + 3543504944422004864 | 4 / 4 | n/a | n/a | Not settled |
| SWM-020 | 3804439802678353664 + 3804439806973915136 | 4 / 4 | n/a | n/a | Not settled |
| SWM-022 | 4173255138379329280 + 4173255138381749376 | 4 / 4 | 3.37 | 128.4 | Doubtful: velocity_clean |
| SWM-047 | 6862308981012117376 + 6862308946650702336 | 4 / 4 | 22.22 | 734.7 | Doubtful: bound_sideways, velocity_clean |
| SWM-010 | 2526551074929893760 + 2526551074929875456 | 3 / 5 | n/a | n/a | Not settled |
| SWM-031 | 5330711239397558528 + 5330711200738182912 | 3 / 5 | 29.86 | 170.1 | Not settled |
| SWM-001 | 1010496407638414208 + 1010496407638414080 | 3 / 4 | 4.31 | 143.1 | Not settled |
| SWM-003 | 1136299607511249920 + 1136299607511249664 | 3 / 4 | 7.59 | 210.2 | Not settled |
| SWM-007 | 2018772278575147392 + 2018772209855667712 | 3 / 4 | 12.18 | 74.5 | Doubtful: same_distance, velocity_clean |
| SWM-011 | 2763718305727188480 + 2763718310021863936 | 3 / 4 | 1.9 | 221.3 | Doubtful: separation, same_distance, bound_sideways, velocity_clean |
| SWM-013 | 3065157737833128960 + 3065157733540755712 | 3 / 4 | 8.61 | 166.5 | Doubtful: bound_sideways |
| SWM-014 | 3159707147889695232 + 3159707147889776768 | 3 / 4 | 21.12 | 130.8 | Not settled |
| SWM-016 | 3249623559539171840 + 3249623525179433600 | 3 / 4 | 7.09 | 136.4 | Not settled |
| SWM-019 | 3677548090589504512 + 3677548090589505152 | 3 / 4 | 13.44 | 101.3 | Not settled |
| SWM-021 | 3855897702772946432 + 3855897741427820416 | 3 / 4 | 25.7 | 103.0 | Not settled |
| SWM-023 | 4332825066191090560 + 4332824963111875584 | 3 / 4 | 10.02 | 112.3 | Doubtful: bound_sideways |
| SWM-024 | 4426450714681115520 + 4426450714681115904 | 3 / 4 | 16.54 | 47.9 | Not settled |
| SWM-026 | 4601925245687694208 + 4601925314407171968 | 3 / 4 | 26.97 | 120.1 | Doubtful: bound_sideways |
| SWM-027 | 4742712555663152128 + 4742712555663152000 | 3 / 4 | 4.64 | 146.7 | Not settled |
| SWM-030 | 5092675905509776000 + 5092675905509775872 | 3 / 4 | 7.34 | 159.5 | Doubtful: bound_sideways |
| SWM-033 | 5454334691822546944 + 5454334691822547584 | 3 / 4 | 6.52 | 181.5 | Doubtful: bound_sideways, bound_3d |
| SWM-036 | 5877035438834451968 + 5877035443158194432 | 3 / 4 | 19.58 | 142.7 | Doubtful: bound_sideways, velocity_clean |
| SWM-037 | 5926609497551280512 + 5926609497551280640 | 3 / 4 | 26.14 | 124.5 | Not settled |
| SWM-041 | 6154994525251884032 + 6154994525250646784 | 3 / 4 | 7.78 | 72.5 | Not settled |
| SWM-044 | 6315103858004162944 + 6315103858004070272 | 3 / 4 | 18.57 | 115.5 | Not settled (a companion may be a brown dwarf) |
| SWM-046 | 6451743917495296896 + 6451743951853726848 | 3 / 4 | 11.68 | 196.3 | Doubtful: bound_sideways |
| SWM-048 | 709766474065832576 + 709766577145046912 | 3 / 4 | 18.66 | 181.0 | Doubtful: bound_sideways |
| SWM-028 | 4954464819997360896 + 4954464854357099520 | 2 / 4 | 8.44 | 130.5 | Doubtful: bound_sideways |
| SWM-032 | 5434238123230465664 + 5434238127534396416 | 2 / 4 | 1.3 | 91.0 | Doubtful: separation, same_distance, velocity_clean |
| SWM-040 | 6104630089475244160 + 6104630089475243520 | 2 / 4 | 17.78 | 124.3 | Not settled |
| SWM-042 | 6225353236386617856 + 6225353232089225856 | 2 / 4 | 9.14 | 129.2 | Doubtful: same_distance, bound_sideways |
| SWM-050 | 958809362449568640 + 958809465527118336 | 2 / 4 | 21.63 | 199.8 | Not settled |

**Reference systems (not in the table).** Swarm (TTC-0043, TIC 71670626): seven bodies claimed; the 150 arcsec ring recovers its far group at 114 arcsec. The pair from the 7 Dec 2026 rpinho write-up is **SWM-009**: it is in the table, it counts 4 solid / 5 possible, and it fails the 3D speed and velocity-contamination tests.

## What this does not show
- Counts are of bodies, not resolved stars; a companion near the brown-dwarf limit may not be a star.
- The 3D speed test (line of sight) could be run for few groups because most stars have no systemic velocity.
- The refit uses a single-orbit model; a star with two real orbits is fitted with one.
- No TESS eclipse check, no per-visit velocity refit, and no imaging has been done for any group.
- Gaia published per-visit positions for only about 9 in 10 of these stars.

## What would settle a group
Refit the per-visit velocities from the same bulk files and check the same period appears in position and velocity; look for eclipses in TESS; high-resolution imaging for the close pairs.

## Run it yourself
`python3 searches/TTS-0254/scripts/s03_refit.py sizes.txt out.json <Gaia id> [<Gaia id> ...]` refits any list of stars (about 45 seconds each). In GitHub Actions the workflow "TTS-0254 refit" takes an optional list of ids. Scripts and data: [`scripts/`](scripts/), [`data/`](data/). Search pages: [TTS-0251](../TTS-0251/README.md) and [TTS-0254](README.md).


## Update 8 Dec 2026: radial-velocity check (TTS-0259)
Gaia's per-visit radial velocities were fitted for all 100 stars ([TTS-0259](../TTS-0259/README.md)). They show 36 of 62 testable companion periods, add a solid body to 7 groups (SWM-002, 009, 011, 023, 031, 042, 049; SWM-009 becomes 5 solid), make the 3D speed test unsettled for SWM-039 and most other groups (14 not bound, 14 unsettled, none firmly bound), and move SWM-012 from Holds to Doubtful. The updated grades and counts are in `searches/TTS-0259/data/swarm_catalog_v2.csv`; the table above is the first version.

## Update 9 Dec 2026: stricter blending cut (TTS-0283)
A second speed test keeps only velocity visits with clean Gaia status flags and the neighbour off the scan line, an idea from Seth Ruble's independent check of SWM-009 ([his repository](https://github.com/rubleseth/gaia-dr4-quintuple-verification)). Result ([TTS-0283](../TTS-0283/README.md)): 0 bound, 14 not bound, 5 unsettled, 31 unmeasured. With the TTS-0259 method too, 16 groups are not bound by at least one test and 5 are unsettled in both (SWM-009, 017, 038, 039, 043). Two groups become doubtful (SWM-006, SWM-024), so the grades are now 11 hold, 22 doubtful, 17 not settled; the newest table is `searches/TTS-0283/data/swarm_catalog_v3.csv`. Gaia's motion correction is applied to one star only in 18 of 35 pairs with velocities on both stars, which adds an unmeasured uncertainty of up to several tenths of a km/s to those gaps.
