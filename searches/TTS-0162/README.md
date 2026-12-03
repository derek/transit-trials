# TTS-0162: Gaia DR4's light speed-only companions, wider list (Gaia B15b), partial run

**Result: partial run, no TESS search done. The sample is built: Gaia DR4 lists 28,903 stars with a short
(0.5-30 day) speed-only orbit and a companion light enough to be a brown dwarf or a very small star. The TESS
search could not start because NASA's star catalogue service (MAST) was down for the whole run (server errors and
time-outs from 04:55 to 05:20 UTC), so no star could be matched to its TESS light curve: unmeasured.** A cheap check
inside Gaia's own tables found 3 stars where Gaia also saw eclipses at exactly the orbit period. They are queued as
leads; their rough host-star masses suggest small stars rather than brown dwarfs. No candidate.

## The idea in plain words
Gaia measures how fast stars move toward and away from us. When that speed swings back and forth on a regular cycle,
something unseen is pulling on the star. Last run (TTS-0161) checked the 61 stars Gaia's team itself listed as possible
planets. This run starts the wider list: every DR4 speed-only orbit shorter than 30 days whose swing is small enough
that the companion weighs under about 80 Jupiter masses (the top of the brown-dwarf range) if the star is like the Sun.
If such a companion also passes in front of its star, TESS would see a dip at Gaia's period, giving the companion's
size. TTS-0161 found no new dips where about 3-4 were expected, a hunch that some short speed-only orbits are not real;
this wider list was meant to test that hunch with many more stars.

## What was done
1. **Sample** (scripts/b00_sample.py). The whole DR4 `nss_two_body_orbit` table, read from ESA's bulk Parquet files
   (1,788 files, 2.5 GB, 3 Dec 2026 04:52 UTC). 609,778 speed-only orbits (SB1 or AstroSpectroSB1). Kept: period
   0.5-30 days, speed swing measured at least 5 times its error, mass function under 3.85e-4 solar masses (the
   companion's minimum mass is under ~80 Jupiter masses for a 1-solar-mass star; heavier host stars push it up), and
   not on Gaia's RV planet list (done in TTS-0161). **28,903 stars** (`data/b15b_sb1_lowmass.csv.gz`).
2. **TESS star match: unmeasured.** Speed-only orbit rows carry no sky position, so stars are matched to the TESS
   Input Catalog by Gaia id at MAST. The first query (58 batches of 500) ran 15 minutes without an answer; a 3-star
   query then timed out and MAST's API returned server error 500. The CDS mirrors of the catalogue did not answer
   either (connection reset; the Harvard mirror has no table service). So no light curve was loaded and no star was
   searched. scripts/b01_select.py (pick the brightest dwarfs with minimum mass under 80 Jupiter masses from the TIC
   host mass) is ready for the next run.
3. **Gaia's own eclipse list** (cheap, no outside service). 16 of the 28,903 stars also have a DR4 eclipse solution
   (`EclipsingBinary`). For 3 of them the eclipse period equals the speed-only orbit period within 0.02%
   (`data/b15b_sb1_with_gaia_eb.csv`, `data/eb3_pos.csv`):

| Gaia DR4 id | Orbit period (d) | Speed swing (km/s) | G mag | BP-RP | Reading |
| --- | --- | --- | --- | --- | --- |
| 2951130032622172544 | 1.7621 | 10.5 | 6.75 | -0.03 | hot, bright star (about 200 pc): host likely 2-3 Suns, so the companion is likely over 100 Jupiter masses, a small star |
| 6138145639130739584 | 0.8020 | 16.6 | 10.39 | 0.49 | F-type star about 600 pc away, a little brighter than a main-sequence star: host likely ~1.5 Suns, companion near 80-90 Jupiter masses |
| 5817287603328976512 | 0.8408 | 15.7 | 10.42 | 0.55 | the same kind of F-type star, about 600 pc away: same reading |

   The host masses here are rough guesses from colour and brightness, not measured. A companion near 80 Jupiter
   masses that Gaia sees eclipsing is most likely a very small star (an "EBLM" pair), which is common, but it could
   be a heavy brown dwarf. None was checked against the TOI, eclipsing-binary or literature lists (MAST and CDS down):
   **unmeasured**. They are queued as leads, not candidates. The other 13 stars have Gaia eclipse periods unrelated
   to the orbit (often a fraction of a day): probably a different variable signal or a blend.

## Novelty
Nothing is claimed. The 3 leads come from Gaia's own published tables; any TESS or literature check comes later.

## Verdict rows
None written: the verdicts table is keyed by TIC id, and no star got a TIC id this run. The next run writes one
`search.screened` row per searched star (real and upside down), as in TTS-0161.

## Suggested test improvements
none (this run tested nothing; the outage is unmeasured, not a test weakness)

## Not done / for later (queued in the ledger)
- B15b slice 1: TIC match by Gaia id for the 28,903 stars (or the brightest few thousand; MAST took over 15 minutes
  for 28,903 ids even before it failed, so match in smaller sets), then the TTS-0161 search on the brightest ~200
  dwarfs (scripts/b01_select.py, then TTS-0161's s03-s10; s03/s08 with pmax 62 d), with decoys and one fake per star.
- The 3 Gaia-eclipse leads above: TIC, TOI/EB lists, TESS fold at the Gaia period, depth and odd/even.
- B15b part (a) (the 7 Gaia-RVOI stars without a DR4 orbit and the 4 without a TIC match) was not started: also
  blocked on MAST and Gaia DR3/VizieR services.

## Files
- `scripts/b00_sample.py` (sample + Gaia eclipse cross-match), `b02_positions.py` (positions of the 3 leads via
  `bulk_dr4.py`, a copy of TTS-0161's), `b01_select.py` (slice choice for the next run, not yet run).
- Bulk DR4 files stay on local disk; regenerate with the curl loop described in b00_sample.py.
- Model and toolkit: `provenance.json` (claude-opus-5-5, DIPLO pinned version).
