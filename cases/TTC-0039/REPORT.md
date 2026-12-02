# Limbo (TOI-173.01, TIC 270341214): Weak candidate

**Result: TOI-173.01 is a Weak candidate.** The dip is real and on the target. Gaia's speed measurements rule out a
small star orbiting the target, and the false-positive score is low (TRICERATOPS FPP 0.19%, mean of 20 runs). But
three of our toolkit's quick tests and LEO-Vetter fail. They fail on a cleaned light curve that keeps only about half
of this long dip, and the uncleaned dips measured one by one disagree with them. We report the failures as they are.
This is a NASA candidate (TOI-173.01, alerted 30 Aug 2018), not our find. It is not confirmed, and nothing was
submitted anywhere.

Re-tested on 2 Dec 2026, before Gaia DR4, as one of five long-unsettled NASA candidates (thread "Prep long-stuck
NASA candidates for DR4").

## What NASA saw and what has been done since

TESS found the dip in its first month of science (Sector 1, 2018). NASA lists it as a 6,351 ppm, 8.1-hour dip every
29.75375 days, about 12 Earth radii, still a planet candidate (PC) with both the TESS team and the follow-up working
group (ExoFOP, fetched 2 Dec 2026; `data/exofop_270341214.json`). Since then ExoFOP has gathered 22 ground-based light
curves, 3 sharp images and 29 spectra. Many of the early light curves chased other possible periods, because the
first TESS sectors left the period uncertain. One LCO/NRES note reads "16 RVs 2018-10-06 to 2019-09-17: No
significant RV variation (Suspected Diluted EB?)". In 2024 NASA added a second, small candidate on the same star
(TOI-173.02: 9.17 days, about 300 ppm, about 2.6 Earth radii). We did not test that one.

## What we did

1. **DIPLO 0.2.0, full config** (`diplo TIC270341214 --period 29.754 --config full`; output `diplo/`). The search
   finds the dip at 29.7536 days with a score of 22.0, above this star's cutoff of 14.9. That cutoff comes from the
   same search on the upside-down light curve, and no upside-down signal passed the other gates. Three quick tests
   came out outside their cutoffs: size (8.8 Earth radii against 8), flat between dips (7.1 against 3), and one dip
   carrying 47% of the signal (against 30%). DIPLO therefore stopped before its deep tests.
2. **Deep tests and TRICERATOPS anyway** (`scripts/deep_spoc.py`, output `data/deep_spoc.json`). The 8 Earth radii
   size cutoff is built for small-planet hunts, so, as for Goliath (TTC-0023) and Outsize (TTC-0036), we ran DIPLO's
   unchanged deep tests (`deep_tests_v8`) and 20 TRICERATOPS runs.
3. **Each dip measured on its own** in the uncleaned light curves (`scripts/per_dip.py`, `data/per_dip.json`).
4. **LEO-Vetter's own messages** (`scripts/leo_detail.py`, `data/leo_detail.json`), to see which flag it raised.
5. **Gaia DR3's speeds** against a hidden star on the 29.75-day orbit (`scripts/gaia_rv_check.py`,
   `data/gaia_rv_check.json`).
6. Literature look-up (`literature/`), the ExoFOP record, sky and TESS pictures, the stacked TESS movie, the 3D map
   entry, the DR4 predictions (`predictions/`) and the verdicts rows (`scripts/record_verdicts.py`).

## Results

| Test | Outcome | What we measured | Would a background eclipsing pair also pass? |
| --- | --- | --- | --- |
| Search vs upside-down cutoff | pass | SDE 22.0 against 14.9 | yes |
| Size (quick, cutoff 8 Earth radii) | **fail** | 8.8 Earth radii on the cleaned curve; about 11-12 on the uncleaned dips | n/a |
| Flat between dips (quick) | **fail** | 7.1 against 3; with slow wiggles allowed, 1.02 (passes), but leftovers above 3% of the dip | n/a |
| Not one glitch (quick) | **fail** | one dip 47% of the signal on the cleaned curve; 29% at most on the uncleaned dips | n/a |
| Odd = even (toolkit) | pass | 2,860 ± 40 against 3,150 ± 40 ppm (0.4 on its scale, cutoff 3) | partly |
| LEO-Vetter | **fail** | false-positive flag for odd/even: 3,120 ± 80 against 1,380 ± 90 ppm; no false-alarm flag | partly |
| Secondary eclipse | pass | −92 ± 21 ppm halfway round | yes |
| Every season | pass | signal-to-noise 16.8-76.7 in each of 4 seasons | yes |
| Star spin | pass | 3.9-day weak cycle, unrelated | yes |
| Dip shape | pass | flat-bottomed; big eclipsing body worse by Δχ² 169, V shape by 526 | no |
| Dip length vs star density | pass | 0.36 ± 0.05 against 0.54 ± 0.07 solar (2.0 sigma) | partly |
| Pixels | pass | target is the best host in 9 sectors; next best worse by Δχ² 6,959 | no (for catalogued stars) |
| Faint neighbours | pass | none within 6.3 magnitudes left unexcluded | no |
| Sharp images (ExoFOP, literature) | pass | nothing within 7.1 mag at 1″ (SOAR 2018), 6.5 mag at 0.5″ (Gemini 2022, 832 nm); a fake needs one within 5.6 mag | partly (not within ~0.15″) |
| Gaia DR3 flags | pass | RUWE 1.03, no orbit, single light peak, speed scatter 0.65 km/s (cutoff 8.4) | yes |
| A star orbiting the target (our check) | pass | Gaia's 7 speeds spread 1.6 km/s; a 0.08-solar-mass star would give 4.2-4.8 km/s; under 5 in 10,000 simulated sets that small | yes (a background pair is not tested) |
| Hold-out halves (recorded only) | not measured | weaker half at S/N 23 but 0.46 of the depth (pass needs 0.5-2) | n/a |
| TRICERATOPS | pass | FPP mean 0.0019 over 20 runs (range 0.0000003 to 0.013), NFPP 0 in every run. Assumes the dip is real and a typical target | n/a |
| ExoMiner++ (published, information only) | info | score 0.42, labelled likely false positive (Valizadegan et al. 2025) | n/a |

### Why the toolkit's cleaned dip is shallow

DIPLO cleans each light curve before searching: it bins to 15 minutes, removes the star's slow changes with a running
median, and removes a spot pattern. On this star the cleaned dip is 3,030 ppm. The seven uncleaned dips, measured one
by one against a straight line fitted either side, are 5,620 (Sector 1), 5,630 (13), 3,960 (27), 5,800 (28), 4,210
(39, partly covered), 5,660 (66) and 5,480 ppm (68) (`data/per_dip.json`). NASA's fit gives 6,351 ppm. Published
fits (EXOFASTv2 on ExoFOP; Montalto et al. 2020; Berger et al. 2026) find a radius ratio of 0.074-0.076, which is
about 5,500-5,800 ppm. So the cleaning removes about half of this 8-hour dip, and does so unevenly from dip to dip.
That explains the low size, the leftover structure, the one heavy dip and LEO-Vetter's odd/even flag better than an
eclipsing pair of stars does: the uncleaned odd dips (5,630, 5,800, 4,210 ppm) and even dips (5,620, 3,960, 5,660,
5,480 ppm) overlap. Our per-dip method is simple and separate from the toolkit's tests, so it explains the failures
but cannot replace them. Unless a test is re-run with a frozen, scorecard-checked change, its failure stands.

### Tier

The project's rule file (`rules/gauntlet.yaml`) would call any quick-test failure ruled out. As for Goliath and
Outsize, we treat the size cutoff as a small-planet triage line and judge the case on all the evidence. A planet on
the target remains the likeliest explanation. Gaia rules out a star orbiting it, sharp images rule out bright
neighbours, and the TRICERATOPS score is low. But four standard tests fail, so it is a **Weak candidate**, not
Vetted. It cannot be a Strong candidate while any test fails, whatever the FPP.

## What Gaia DR4 would need to show

Numbers in `predictions/gaia_dr4.json` (`predictions/gaia_dr4.py`); Gaia DR3 4631997507182253184.

- **Speeds:** DR4 publishes dated speeds. If they swing by 4 km/s or more every 29.75 days, a star orbits the target,
  and the case is ruled out. A swing of about 0.7-0.8 km/s would point to a brown dwarf. No swing at that period fits
  a planet (a Jupiter-mass planet gives about 50 m/s, far below Gaia's noise). Fewer than 10 dated speeds is unmeasured.
- **Orbit:** a 0.08-solar-mass star on this orbit would move the target by 77-88 micro-arcseconds, which DR4 should be
  able to see at magnitude 9.2. A planet of 13 Jupiter masses or less moves it by at most 14. An orbit at 29.75 or
  59.5 days counts against a planet.
- **Brightness snapshots:** the star is in a dip only 1.1% of the time, so we expect less than one of DR4's roughly 65
  snapshots inside a dip. If one falls there, it should be 0.36-0.64% fainter (4 sigma for one snapshot). None in a
  dip is unmeasured, not a pass.
- None of these can tell a planet from a pair of stars hidden within about 0.15 arcsecond. Only spectra or imaging
  can rule that out.

## Caveats

- The failed tests and the TRICERATOPS runs use the toolkit fit's shrunken depth (3,120 ppm). A TRICERATOPS run with
  the full depth may give a different FPP.
- We have not seen the 16 NRES speeds or the 7 CHIRON spectra behind ExoFOP's notes; "no significant RV variation"
  agrees with Gaia but is only a note.
- TESS also imaged the star in Sectors 67, 93, 94 and 95, which have no SPOC or TESS-SPOC light curve. DIPLO 0.2.0
  does not read them.
- The stacked TESS movie has only one clean transit in one camera orientation, so it shows no detectable dip.

## Suggested test improvements

- **Long dips shrink in DIPLO's cleaned light curve.** Evidence from this run: the cleaned dip is 3,030 ppm against
  4,000-5,800 ppm for whole uncleaned dips (median 5,620). That one effect made 4 tests fail: size, flatness, the
  one-dip share and LEO-Vetter's odd/even check. The obvious fix is a longer cleaning window, or masking the dip
  while cleaning, for long dips. The cost: a longer window leaves more of a spotted star's wiggles in, which raises
  false alarms, and masking must be done the same way on the upside-down run. How sure: likely (one star, but a clear
  cause). It belongs with the pulsating-star fix planned for DIPLO 0.6 as a check, not a change made here.

## Sources

ExoFOP (fetched 2 Dec 2026), MAST TESS light curves and TESScut images through the shared cache, Gaia DR3 (via
`lc.gaia_for_tic`), and the literature listed in `case.yaml`. Every number above is recomputed from the files named
here. The work was done by an AI assistant (Claude, model claude-opus-5-5) using DIPLO 0.2.0 (Transit Trials
release v1.16).
