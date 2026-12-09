# Two spotted red dwarfs, TIC 233580770 and TIC 353873238: not on any variable-star list we could reach

**Result: unlisted. Neither star is on a variable-star list that answered. TIC 233580770 shows up only as raw brightness
measurements (TEQUILA light-curve table, NSVS photometry), with no period or type given; TIC 353873238 is on nothing that
answered, but one wide catalogue sweep for it timed out. Nothing here is a candidate, no case is opened, and no test changed.**

Run 9 December 2026 (about 3:40 AM Pacific) by Claude (model `claude-sonnet-5-5`) as the hourly run for queue file Q-0027.
DIPLO 0.17.2 (newest official release, source PyPI; same as the pin), used only to run the catalogue pre-filter. Text
written by hand (no Platform-credit draft). Numbers: `data/prefilter.csv`, `data/prefilter_sources.json`.

## What we looked for (topic intro)
- **What:** two small red stars (TIC 233580770, 0.3716 d; TIC 353873238, 0.4808 d) that TTS-0019/0020 judged to be spotted, fast-spinning stars. Does any star catalogue already list them?
- **Why:** an unlisted regular variable is a small curiosity (C-0002, C-0003); a listed one needs no more attention.
- **How:** the pre-filter's all-catalogue sweep (`--wide`: every VizieR catalogue within 5 arcseconds, SIMBAD, Gaia DR3 and DR4 binary-orbit tables).

## Prediction and result
Prediction (posted at the start): both are listed as spotted or rotating variables, or at least not as eclipsing pairs; no catalogue answering means unmeasured.
**Partly met.** Neither is listed as an eclipsing pair. Neither is listed as a spotted or rotating variable either: they are unlisted.

## What was found
- **TIC 233580770** (`data/prefilter.csv`, status "listed" by the pre-filter's rules). Matches: the TEQUILA table of TESS-image light curves (Ogunwale et al. 2025, J/A+A/704/A317), which holds its brightness measurements per sector (T about 12.7-13.2) with no period or variable type; NSVS (II/287), a 14.07 mag brightness point; Boettner et al. 2024 (a catalogue of star properties for planet-yield estimates). None of these says "variable" or gives 0.3716 d. It also has a Gaia DR4 two-body orbit with P = 1642.7 d (flagged only; not near 0.3716 d, 2x or 1/2), consistent with the long-orbit companion TTS-0020 inferred from Gaia's acceleration. A second hand query of VizieR Harvard for the two tables gave the same matches (Strasbourg copy down).
- **TIC 353873238:** no match in the lists that answered (Gaia cone Heidelberg, SIMBAD Harvard, Gaia DR3 orbits ESA TAP). The all-VizieR sweep failed (Strasbourg returned 404, Harvard cut the connection, and a repeat run of 8 minutes timed out), so the all-catalogue part is **unmeasured** for this star. Hand queries of the Harvard copy for the TEQUILA and NSVS tables found nothing within 5 arcseconds.
- Hand queries for ASAS-SN, ZTF, ATLAS and VSX tables returned empty answers, but I could not show those queries work on a known star, so they count as **unmeasured**, not as "not listed".

Not measured: ZTF, ASAS-SN and ATLAS variable lists (see above); the all-VizieR sweep for TIC 353873238; SIMBAD from Strasbourg. The light curves were not re-read: this run is a catalogue check only. TTS-0020 stays the record of what the stars look like.

## Hunch
Hunch: none this run.

## Suggested test improvements
None. (The `--wide` sweep is slow and fragile while VizieR Strasbourg is down; that is an outage, unmeasured, not a test weakness.)
