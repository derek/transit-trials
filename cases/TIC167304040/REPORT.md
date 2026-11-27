# TIC 167304040 (ASAS J063202-6750.7): eclipsing pair with a slow timing drift

**Status: survives as "probably a third star, orbit unknown". The weakest of the four triple candidates.**

## What it is
Two stars eclipsing each other every **5.819 days** in a slightly oval orbit, about 2,100 light-years away. Their eclipse times show two things:
1. The two kinds of eclipse slowly drift apart and together. That is the oval orbit turning, which is expected and not news.
2. On top of that, **both** kinds of eclipse drift together by about 30 minutes over 2019-2026, along a curve. That common drift is what a third star on a long orbit would do.

## How we tried to kill it (26 Nov 2026)
| Test | Result |
|---|---|
| Re-timed from scratch (20 sectors, 140 eclipses) | 29.5 min common drift, as on 24 Nov |
| Biggest wobble this star's own noise can fake (12 trials) | 1.4 min, vs 29.5 min real (21×) |
| Hidden fake wobbles | Found every time, **but** the method returned orbits from 9 to 27 years and sizes from 5 to 34 minutes. TESS has only 6.5 years of data, too short for a full cycle |
| On the right star? Pixel test, 4 sectors | On target (0.9 ± 0.1"); no Gaia star within 100" is bright enough |
| Independent evidence | None. Gaia RUWE is normal (1.12) and there's no acceleration solution. Gaia's own orbit (0.756 d) doesn't match the eclipses and looks like a Gaia error |
| Already known? | 19 papers. Kim+2018 found no apsidal motion or third body in older, noisier data; Tang+2025 measured the orbit shape. No third-star claim |

## Verdict
The drift is real (not noise, not the turning orbit), and a long-period third star is the natural explanation. But the earlier "about 9 years" was over-precise: the orbit can't be measured yet, and nothing else confirms a third star. Treat it as a lead, not a finding. Gaia DR4 or more years of TESS data are needed.

## Files
`figures/TIC167304040_etv_retest.png`, `figures/TIC167304040_timing_2026-11-24.png`. Data and code: [`searches/stellar-retest-2026-11-26/`](../../searches/stellar-retest-2026-11-26/).

## Update, 27 Nov 2026: the orbit is measured
**Status now: survives, with a measured outer orbit.** Eclipse times from the ASAS survey (2000-2009) were added to TESS, giving 26 years. The drift repeats on a **15.9-year** cycle (15.5-16.3 in fake-orbit trials), swing ±26.5 minutes, eccentricity 0.37. The third star must weigh **at least 1.2 Suns**.

| Test | Result |
|---|---|
| Steady period change instead of a third star | Fits about 100 times worse (2,635 against 26) |
| Hindcast: TESS-only best fit, scored on the unseen ASAS points | 13 for 8 points; other orbit lengths 40 to 1,000 |
| Ten hidden fake 16-year wobbles | All recovered, 15.5-16.3 years |
| Extra light a 1.2-Sun star must add | Found twice: eclipse fit wants 30% (none is worse by Δχ² 216); Gaia brightness 25-45% above the pair's |

Forecast: eclipses 16 minutes ahead of the average schedule by mid-2027, 26 by 2030. Full account: [27 Nov report](../../searches/settle-leads-2026-11-27/REPORT.md). Figure: `figures/TIC167304040_oc_26yr.png`.

## Update, 27 Nov 2026 (later): a spectrum weighs the pair, and a paper draft
A public GALAH spectrum from 15 Jan 2017 shows **two sets of lines 43.6 ± 0.9 km/s apart** in all four colour bands. They are the two eclipsing stars. With the eclipse geometry this gives a combined velocity swing of 148 km/s (Gaia's own figure: 146) and a pair mass of **about 1.9 Suns** (1.6 to 2.4).

**Correction.** The earlier update assumed the pair weighed 2.4 to 2.8 Suns and so quoted a third star of at least 1.2 Suns. With the measured pair mass the minimum is **about 1.0 Suns** (0.9 to 1.2). The orbit (15.9 years) does not change.

| Test | Result |
|---|---|
| Two line sets are the eclipsing pair? | Yes: velocity gap matches Gaia's swings (148 against 146 km/s), and their midpoint (44.2 km/s) matches Gaia's centre velocity (44.0 ± 0.6) |
| Third set of lines | Not found. Planted fake stars are found if they spin slowly (15% line strength, 4 of 4 bands), never if they spin fast. **Not measured** for a fast spinner |
| Extra light, redone with the measured mass | Eclipse fit 30% of the pair's light; Gaia brightness about 70% (47 to 94%). Both need extra light; they disagree on how much |

Paper draft: [`paper/TIC167304040_paper_draft.md`](paper/TIC167304040_paper_draft.md). Not submitted anywhere. Spectrum analysis: [`spectrum/`](spectrum/README.md). Figure: `figures/TIC167304040_line_profile.png`.
