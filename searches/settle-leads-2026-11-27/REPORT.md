# Settling four undecided NASA candidates and our two leads (27 Nov 2026)

**In one line:** one lead became a measured result (TIC 167304040 has a third star on a 16-year orbit), one NASA candidate
moved up to "survives every vetting test" (TOI-7900.01), and four stay unsettled, each with the one observation that would finish it.

Nothing here was sent outside the project.

| Object | Before | Now | What changed | What would settle it |
|---|---|---|---|---|
| **TIC 167304040** (our triple-star lead) | Lead: a drift, orbit unknown (9 to 27 years) | **Survives: third star, 15.9-year orbit** | Eclipse times from the ASAS survey (2000-2009) added to TESS; the drift repeats | Gaia DR4 (2 Dec 2026); a third set of lines in existing spectra |
| **TOI-7900.01** | Lead: pixels couldn't place the dip | **Survives every vetting test** (not validated) | Calibrated pixel test excludes the last possible neighbour | Sharp imaging (companion under 2") |
| **TOI-7879.01** | Lead: target or a star 8" away | Lead, leaning to the target | The 8" star is disfavoured at 2.8 scatters; 3 needed | One ground-based transit light curve; then spectra |
| **TOI-7737.01** | Lead: planet or small star | Lead, unchanged | No new data exist | Two or three radial velocities |
| **TOI-7673.01** | Lead: pixels can't confirm the target | Lead, unchanged | Shown that the pixels have no power here at all | Ground-based light curve or sharp imaging |
| **TOI-7930.02** (3.18 d; TIC 4206066) | Lead: fails pixels, noise test, FPP | Lead, unchanged | Pixel pull is smaller with the newer fit but still there | Sector 110 light curves (due soon), imaging |

## TIC 167304040: a drift became an orbit

Two stars eclipse every 5.819 days. TESS (2018-2026) showed both kinds of eclipse drifting together by about half an hour,
which a third star would cause, but six years was too short to see the drift turn around. The 26 Nov re-test rightly
downgraded it: hidden fake wobbles came back with periods anywhere from 9 to 27 years.

**New data.** ASAS, a small ground-based survey, watched this star from 2000 to 2009 (999 usable points, each good to 2%).
One point says little, but a season's worth pins the eclipse time to 5-28 minutes. We also timed every TESS sector in three
pipelines, adding 2018 and 2020-21.

**Result.** Over 26 years the eclipses run late, early, late again:

- Outer orbit **15.9 years** (15.5-16.3 in fake-orbit trials), eccentricity 0.37, swing ±26.5 minutes.
- Third star: **at least 1.2 solar masses** (a minimum, because the orbit's tilt is unknown).
  **Corrected later on 27 Nov: at least about 1.0 solar masses (0.9 to 1.2).** A public GALAH spectrum shows the two eclipsing stars as two line sets, which weighs the pair at about 1.9 Suns, not the 2.4 to 2.8 assumed here. See [`cases/TIC167304040/spectrum/`](../../cases/TIC167304040/spectrum/README.md).

![Eclipse timing 2000-2026](figures/TIC167304040_oc_26yr.png)

**How we tried to break it**

| Test | Result |
|---|---|
| Does it need a third star? A steadily changing period instead | Fit score 2,635 (best smooth curve) against 26 for the orbit, on 48 points |
| Hindcast: fit TESS only, then look at ASAS | TESS alone allows 9 to 80 years. Its best fit (15.8 years) lands on the ASAS points with a score of 13 for 8 points, nothing adjusted. Every other allowed length misses (40 to 1,000) |
| Hide a fake 16-year wobble at the real dates, 10 times | Came back at 15.5-16.3 years and 25.7-27.4 minutes every time |
| Leave out each ASAS season in turn | 14.9 to 16.2 years |
| Both kinds of eclipse move together? | Yes, in TESS (about 1 minute) and in ASAS (within errors). A turning orbit would move them apart |
| A star that heavy should be bright. Is there extra light? | Yes, two ways. The eclipse shapes want 30% extra light (none is worse by Δχ² 216). Gaia's brightness is 25-45% more than the eclipsing pair should give |
| Gaia's view of the star's path | No sign (RUWE 1.12). Not decisive: if the third star is about as bright per unit mass as the pair, the centre of light barely moves |

**Forecast, so it can be proved wrong.** Eclipses should keep arriving earlier until about mid-2030: 16 minutes ahead of
the average schedule by mid-2027, 26 by 2030.

**Caveats.** The orbit length rests on rough ASAS timings. The extra-light numbers come from a simple two-sphere model and a
blended temperature; they show that extra light is needed, not how much the third star weighs. The spectrum check (later on 27 Nov) found no third set of lines, but could only have found a slow rotator; with the measured pair mass, Gaia's brightness asks for about 70% extra light against the eclipse fit's 30%.

## The calibrated pixel test (new check)

TESS pixels are 21" wide. The standard test asks which Gaia star best explains the light that goes missing during a dip, and
checks itself with one fake dip on the target. For shallow dips that control often wobbles. New here: put fake dips of the
real size on **both** suspects at several other times in the orbit, and see which set the real dip resembles. The score is
how much better the target fits than the neighbour (positive favours the target).

| Candidate | Suspect neighbour | Real dip | Fakes on target | Fakes on neighbour | Reading |
|---|---|---|---|---|---|
| TOI-7900.01 | G 20.0, 19" | +7.9 | −2.3 ± 6.8 (3) | −43.9 ± 6.4 (3) | Neighbour excluded (8 scatters) |
| TOI-7879.01 | G 17.3, 8" | +6.0 | +6.3 ± 8.0 (5) | −15.0 ± 7.6 (5) | Leans target (2.8 scatters); not excluded |
| TOI-7930.01 (11.13 d) | G 18.7, 11" | +24.4 | +20.0 ± 19.5 (5) | −12.6 ± 14.7 (5) | Leans target (2.5) |
| TOI-7930.02 (3.18 d) | G 18.7, 11" | −8.5 | +6.3 ± 5.7 (5) | −18.3 ± 14.6 (5) | Looks like the neighbour, which is too faint to cause it: unexplained |
| TOI-7673.01 | G 16.9, 14" | −51.0 (+3.4 without sector 66) | −13.7 ± 24.7 (3) | −19.6 ± 19.0 (3) | No power: the two fake sets are the same |

We also re-ran the standard test with every available sector (up to 33, against 8-16 before). It changed no verdict.

## Other archives tried

- **DECam (NOIRLab Source Catalog DR2):** 27 images of TOI-7879's 8" neighbour and 5 of TOI-7900's 19" neighbour; none during a dip. Unmeasured.
- **ZTF:** all six targets are too far south, except TIC 4206066, which is too bright for it.
- **TESS Sector 110, second half:** not released yet (checked 27 Nov), so no new data for TOI-7930.
- **TOI-7737's look-alike:** the variable star 238" away with nearly the same period is 11 pixels off and 1.5 magnitudes fainter. It can't add light to the target. Our photometry of it was too noisy (3-40% scatter) to test further.

## Files
`data/tic167304040/` (timings, fit, tests; `summary.json` has the headline numbers), `data/pixel/cal_summary.json`
(calibrated test), `data/pixel/TIC*/` (all-sector host fits), `data/nsc/` (DECam folds), `scripts/`, `PROCESS_NOTES.md`.
Verdicts run `2026-11-27_settle-leads_ea08d3` (20 rows).
