# TOI-4505.01 (TIC 150299840), code name TOI-4505.01: Unconfirmed signal

**Result:** an Unconfirmed signal. The dip every 19.47 days is real and comes from the target star, and its size
and length fit a giant planet. But two of our vetting tests fail, both because the light in TESS's pixels is
disturbed by pulsations; the false-positive score (TRICERATOPS, 7%) is not under the 1.5% line; and Gaia shows that the star has an unseen companion. Our tests cannot say what makes the dip. Gaia DR4
(2 Dec 2026) could narrow it down; what it would need to show is at the end.

This is someone else's candidate (NASA TOI-4505.01). We re-tested it as one of five long-standing NASA candidates
taken through the full case process before Gaia DR4. Nothing has been sent anywhere.

## What it is

- **The star:** a hot F-type star (about 7,000 K), 1.86 times the Sun's width and about 1.5 times its mass, some
  416 parsecs (1,360 light-years) away, TESS magnitude 10.4, deep in the southern sky. It spins fast (about
  70 km/s at its equator, from a CHIRON spectrum on ExoFOP and Gaia's line widths), and Gaia classes it as a
  pulsating star (delta Scuti / gamma Doradus kind) whose brightness changes by about 2%.
- **The signal:** a dip of 0.44% (from the transit fit) lasting 7.3 hours, every 19.4723 days. TESS caught 38 of
  them in 33 sectors between 2018 and 2023.
- **If it is on the target:** an object about 13.4 Earth radii across (1.2 times Jupiter), on a warm orbit (roughly
  1,050 to 1,150 K, depending on the estimate). Warm giant planets are this size. So are brown dwarfs and the smallest stars, which is why
  size alone settles nothing.
- **History:** a search of TESS full-frame images for warm Jupiters (Dong et al. 2021) listed it in April 2021, and
  NASA made it TOI-4505.01 in October 2021. ExoFOP lists 25 ground-based light curves (2020-2025), 12 spectra
  (2021) and three sharp speckle images (2021, 2026), but no published result. It is still a "planet candidate"
  five years on, with NASA's note: "Gaia DR2 RV error 3.76 km/s; strong stellar pulsations; large PC for period".

## How we tested it

DIPLO 0.2.0, the project's toolkit, config `full` (`diplo TIC150299840 --period 19.472 --config full`, output in
[searches/TTS-0142/diplo/](../../searches/TTS-0142/diplo/REPORT.md)), on NASA's TESS-SPOC and SPOC light curves. That run stops after the quick tests,
because two of them are outside their cutoffs (see below). This case asks whether a giant-sized dip is a planet
or a star, so, as for TIC 93622019 and TIC 358943696, we then ran the toolkit's unchanged deep tests and TRICERATOPS anyway
([scripts/deep.py](../../searches/TTS-0142/scripts/deep.py), output [data/deep.json](../../searches/TTS-0142/data/deep.json), in search folder [TTS-0142](../../searches/TTS-0142/README.md)). No test or cutoff was changed.

## What passed

| Test | Result |
| --- | --- |
| Stronger than chance | Search score 37.8 against 14.9 from this star's upside-down light curve |
| Odd and even dips | Match (0.7 of the scatter measure, limit 3) |
| Dip halfway round the orbit | None (−4 ± 30 ppm) |
| Every season | Seen in each on its own |
| One glitch? | No: no single dip gives more than 8% of the signal |
| Dip length fits the star | The dip implies a star density of 0.33 ± 0.06 solar; the star is 0.23 ± 0.03. Within range; a slightly oval orbit (eccentricity 0.12 or more) closes the gap, and Dong et al. fitted about 0.27 |
| Shape | Flat-bottomed, not the V of a grazing eclipse (Δχ² 629 against a V) |
| Which star dims | The target, in 40 sectors of TESS images; the aperture test agrees (0.57 of the missing light in one pixel, like a fake dip on the target) |
| Faint neighbours | Both catalogued stars bright enough to fake the dip are excluded by the pixels |
| Held-out data | The first half of the dips predicts the second half and the other way round (S/N 18.9) |
| Gaia speed scatter | 7.1 km/s per visit, under the 8.4 km/s cutoff |
| Gaia eclipsing binaries nearby | None within 2 arcminutes |

## What did not pass, and why

**Flat outside the dips: outside the cutoff.** Folded on the period, the light between dips wobbles 23 times more
than the noise allows (limit 3). The version that allows for slow, correlated noise gives 2.99, just under its
limit of 3, but the leftover pattern is more than 3% of the dip. This test is seeing pulsations: Gaia classes the
star as a pulsator, and Gomes et al. (2024) find gamma Doradus-type pulsations in its TESS light, which they trace
mostly to two neighbouring stars (TIC 150299832 and 150300832) that share TESS's 21-arcsecond pixels.

**LEO-Vetter: flags a possible false positive ("significant secondary eclipse").** We looked at which part of the
rule fired ([scripts/leo_why.py](../../searches/TTS-0142/scripts/leo_why.py), [data/leo_metrics.json](../../searches/TTS-0142/data/leo_metrics.json)). The rule
fires whenever the light curve's correlated noise is more than 1.8 times its white noise; here it is 3.8. The
"secondary" bump it finds sits a quarter of the way round the orbit, not halfway, has S/N 4.1 (about 1 once the
correlated noise is allowed for), and is smaller than an upward bump it also finds (S/N 5.9). Our own test at
half-orbit sees nothing. So this flag also comes mostly from pulsation noise, not from a clear second eclipse.

**Planet-sized: outside the triage cutoff.** 13 to 15 Earth radii against the toolkit's 8. That cutoff is built for
small-planet hunts; giant planets are bigger, as TIC 93622019 is.

We report all three as they are. DIPLO 0.2.0 is known to struggle with pulsating stars; a fix is planned for
DIPLO 0.6 and will be judged on the deep scorecard, not on this star. Until then the two pulsation-driven failures
keep this case from being Vetted, and we do not overrule them.

## False-positive score

- **TRICERATOPS:** FPP 0.072 as the mean of 20 runs (range 0.0001 to 0.20), NFPP 0
  ([data/triceratops_20runs_2026-12-02.json](data/triceratops_20runs_2026-12-02.json)). Its most likely pictures are a
  planet on the target (61%), a planet on an unseen companion star (30%) and a planet on a star behind it (8%).
  That is above the 1.5% line and not a rejection. It assumes the dip is real and a typical target; this star
  pulsates and Gaia sees a companion, so it is not typical. With every neighbour left in (5 runs) it gives 0.092.
- The first attempt (1-2 Dec) was not measured: NASA's MAST archive stalled ("max retries exceeded"). The second
  attempt, a few hours later, ran normally; both are kept in the search folder (`data/deep_attempt1.json`,
  `data/deep.json`).
- **Kepler/K2:** Kepler and K2 never watched this star.

## What Gaia already tells us

- **A hidden companion.** Gaia DR3 could not fit the star's motion across the sky with a straight line. It needed
  a curving path (a 9-parameter "acceleration" solution, significance 20.8), and its RUWE is 2.48 (about 1 for a
  single star). Something unseen is tugging on the star, most likely a companion star on an orbit of several
  years or more. That is not the 19.5-day object, but it means this is not a single star. Its light could make the
  dip look shallower than it is, so the object could be somewhat bigger than 13 Earth radii.
- **Speeds.** Gaia measured the star's speed 21 times. The scatter, about 7.1 km/s per visit, is under our cutoff,
  and Gaia's speeds for hot, fast-spinning, pulsating stars are noisy. Gaia does flag the speeds as more variable
  than its noise model expects (p = 7 × 10⁻⁷). That could be the wide companion, the pulsations, or a close
  companion; DR3 cannot tell which.

## What others say

- **Dong et al. 2021** (ApJS 255, 6): listed it as a warm Jupiter candidate (19.473 d, about 14.7 Earth radii,
  eccentricity about 0.27), and named it first among a few systems whose transit times may wobble in a regular
  pattern. (The project's verdicts table holds an earlier transit-timing screen of this star.)
- **Gomes et al. 2024** (ApJ 961, 55): pulsation in its TESS light, mostly from two neighbours.
- **Valizadegan et al. 2025** (AJ 170, 287): NASA's ExoMiner++ model scores it 0.41 (spread 0.12) and labels it a
  false positive on its 0.5 line. A trained model's opinion, information only.
- **Umetani et al. 2025** (PASJ 77, 86): left out of a planetary-ring search because the star's brightness varies.
- ExoFOP's sharp speckle images (SOAR 2021; Gemini 2026) show no companion brighter than about 5 to 7 magnitudes
  fainter beyond 0.5 to 1 arcsecond. A companion closer than that, like the one Gaia hints at, would not show.

Full look-up: [literature/literature_lookup.json](literature/literature_lookup.json) (2 Dec 2026, all 29 look-ups
answered).

## What Gaia DR4 would need to show

Gaia DR4 (2 Dec 2026, about 5.5 years of data against DR3's 2.8) should publish this star's dated speed
measurements, about 40 visits, and orbit fits for stars that need them. Numbers:
[predictions/gaia_dr4.json](predictions/gaia_dr4.json) ([scripts/dr4_numbers.py](../../searches/TTS-0142/scripts/dr4_numbers.py)).

1. **A speed swing in step with the dip would rule it out.** If a star makes the dip, the target must swing back
   and forth every 19.47 days (or 38.9 days, if the "dip" is really two equal eclipses). A companion star of
   0.14 solar masses or more would swing it by 7.8 km/s or more, which Gaia can see at about 5 times its noise
   for this star (about 7 km/s per visit). A swing like that, or a DR4 orbit at either period, means a star.
2. **No swing narrows it, but does not settle it.** A giant planet or a brown dwarf (up to 13 Jupiter masses)
   would swing the star by at most 0.75 km/s, far below Gaia's reach here. The smallest stars (0.08 solar masses,
   4.7 km/s) could also hide in the noise. So a flat DR4 speed curve rules out only companions heavier than about
   0.14 solar masses; only precise speeds from a large telescope could go further.
3. **The wide companion should get an orbit.** With twice the time span, DR4 may turn DR3's curving path into a
   full orbit of a few years. That would give the companion's mass, and so how much of its light could be
   diluting the dip.
4. **Gaia's own photometry will not help much.** At 0.44% the dip is small next to the star's own 2% pulsation in
   Gaia's brightness measurements.

If DR4 gives no dated speeds for this star, predictions P1 and P2 are not checkable and the case stays where it is.

## Pictures

The case page shows the real sky (DSS2) and the TESS view of the star, and a stacked movie of TESS images through
the dip. The movie stacks only 3 clean transits from one camera orientation (sector 97), so the dip is not
detectable in it; the page says so.

## Files

- [case.yaml](case.yaml): the website card, tests and predictions
- [predictions/gaia_dr4.json](predictions/gaia_dr4.json): the DR4 numbers
- [literature/](literature/literature_lookup.json): the scripted literature look-up
- Search folder [TTS-0142](../../searches/TTS-0142/README.md): the DIPLO 0.2.0 run ([diplo/](../../searches/TTS-0142/diplo/REPORT.md)), the deep tests
  ([data/deep.json](../../searches/TTS-0142/data/deep.json)), LEO-Vetter's numbers ([data/leo_metrics.json](../../searches/TTS-0142/data/leo_metrics.json)), the
  trimmed ExoFOP record ([data/exofop_150299840.json](../../searches/TTS-0142/data/exofop_150299840.json)) and the scripts

Model: claude-opus-5-5. Toolkit: DIPLO 0.2.0, the version pinned when the run started (release v1.15; main moved to DIPLO 0.3.0 during the run); cutoffs `periodic_gates_v7.yaml`,
`deep_tests_v8.yaml`.
