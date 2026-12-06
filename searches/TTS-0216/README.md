# TTS-0216: second look at three Gaia-orbit eclipse leads from TTS-0165

**Result: all three are pairs of stars eclipsing each other, not planets. The main lead, TIC 165428213, has an
eclipse 11.4% deep, not the 1.8% that TTS-0165 measured, plus a shallow second eclipse a third of the way round its
24.385-day orbit; Gaia's orbit says the companion weighs at least 0.49 times the Sun. TIC 53417999 and TIC 192198579
also show two eclipses per orbit. No planet candidate.** All three are on none of the lists the pre-filter reads
(SIMBAD could not be checked), so two of them are logged as curiosities.

Follow-up of the Queue line added by TTS-0165 (Gaia DR4 orbit stars whose TESS dips line up with Gaia's period),
run 6 Dec 2026 (about 12:40 to 1:30 PM Pacific) on DIPLO 0.8.0. Light curves: NASA TESS-SPOC, through `lccache`
(shared cache, then MAST); every archive answered except SIMBAD (both copies, see below).

## What we found

| Star | Gaia orbit | What TESS shows | Verdict |
|---|---|---|---|
| TIC 165428213 (F star, 7,200 K, 1.8 Sun radii, 340 pc) | 24.385 d, astrometric | flat-bottomed eclipse 11.4% deep, about 13 h, in sectors 22, 45 and 46; second eclipse 0.5-0.9% deep, about 5 h, at 0.318 of the orbit, on all 4 passes TESS caught (sectors 22, 46, 49, 72) | **Ruled out**: eclipsing pair with a red-dwarf companion |
| TIC 53417999 | 14.655 d, astrometric + speed | eclipse 4.0-5.0% on 3 passes, second eclipse 0.8-1.0% at 0.461 of the orbit on 3 passes (sectors 6, 33) | **Ruled out**: eclipsing pair; the star also pulsates (VSX: DSCT/GDOR) |
| TIC 192198579 | 10.580 d, astrometric + speed | eclipse 5.5-6.0% on 6 passes, second eclipse 0.5-0.6% on 7 passes, 0.527 of the orbit apart (sectors 20, 47, 60) | **Ruled out**: eclipsing pair; which star dims is still unmeasured |

Sources: `data/eclipses_<tic>.json` (s02), `data/second_eclipse_165428213.json` (s03), `data/second_check_others.json` (s05),
`data/gaia_mass_165428213.json` (s06). The same measurements on the upside-down light curve find no second dip at those
phases (best upside-down second dip score 12 against 26 for TIC 165428213; 5 against 21; 18 against 1,009).

**Why TTS-0165 saw much shallower dips.** Its script called DIPLO's `periodic.prep` directly, without loading a cutoff
file. In that case prep falls back to the old cleaning rule that deletes points deeper than 20 times the scatter, so it
threw away every point in the middle of the eclipse and kept only the edges (0 of 136 core points survive for
TIC 165428213: `data/prep_depth_165428213.json`). Cutoff files since `periodic_gates_v8` switch the newer rule on, so
DIPLO's own searches are not affected; ad hoc scripts are. For TIC 192198579 the deep eclipse was deleted entirely, so
TTS-0165 saw only the shallow one (0.4%) and took it for the whole signal.

**TIC 165428213's companion is a star.** Gaia's orbit moves the star's light centre by 0.143 milliarcseconds; at its
distance that needs a companion of at least 0.49 solar masses (assuming it gives no light; a glowing one must be heavier).
The flat bottom means the companion passes fully in front of the star, which gives it about 0.6 Sun radii: a red dwarf.

## Checks
- Lists: `tools/prefilter.py` (TOI, CTOI, NASA lists, T16, Gaia DR4 transit, eclipsing-pair, compact-companion and wobble
  lists, Prsa and TESS Ten Thousand eclipsing pairs, SuperWASP, Gaia DR3 eclipsing pairs, VSX eclipsing types; VizieR
  Harvard copy and Heidelberg/ESA Gaia copies answered). None lists any of the three. VSX lists TIC 53417999's Gaia star
  as a pulsating variable (DSCT/GDOR), not an eclipsing pair. SIMBAD: unmeasured (Strasbourg 404, Harvard 504).
- Not run: ASAS-SN, ZTF, KELT and WASP light curves and Gaia DR4 epoch photometry (not needed once TESS showed second
  eclipses); TRICERATOPS (not needed: ruled out); the pixel test for TIC 192198579 (unmeasured, see verdicts).
- Verdict rows: run `follow-up-TTS-0165` in the shared verdicts table (`scripts/s07_verdicts.py`).

## Curiosities logged
- C-0010, TIC 165428213: the eclipses say the orbit is quite stretched (second eclipse at 0.318 of the orbit, eclipses
  13 h and 5 h long: eccentricity about 0.3 to 0.5), while Gaia's orbit gives 0.17. Which is right?
- C-0011, TIC 53417999: a pulsating star in an eclipsing pair, on no eclipsing-pair list we read.

## Hunch
Hunch, not a finding: TTS-0165 called 10 of its 15 eclipse leads "not supported", but it measured them with the same
direct `periodic.prep` call that hid half or more of the eclipse depth on all three stars here. Some of those 10 may be deep eclipsing
pairs whose eclipse middles were deleted. Test: re-measure them with this run's s02 (flattening that keeps deep points).

## Suggested test improvements
- **Ad hoc scripts get the old deep-dip clipping.** `transit.periodic.prep` deletes points deeper than 20 times the
  scatter unless a cutoff file from `periodic_gates_v8` on has been loaded (`keep_deep_dips()` reads an environment
  variable that `gates.load` sets). Evidence: 3 of 3 eclipses in this run under-measured by TTS-0165 (1.8% vs 11.4%,
  2.2% vs 4.5%, and the 5.9% eclipse of TIC 192198579 missed entirely); cause identified (`data/prep_depth_165428213.json`).
  How sure: **clear** for hand-written scripts; DIPLO's own searches load a cutoff file and are not affected. Cost: none
  to DIPLO's results if the newer rule became the default only for calls with no cutoff file loaded (older configs keep
  their results); a warning would also do.

Scripts: `scripts/s01_load.py` (light curves; the files themselves are kept in the project folder,
`hourly-searches/outputs/TTS-0216/`) to `s07_verdicts.py`, run from this folder.
