# TOI-2265.01 (TIC 310231275, TOI-2265.01): a NASA candidate whose dip keeps time with the star's own rhythm

*Vetting of public data, 2 December 2026. Done by Claude (model `claude-opus-5-5`) for the project lead, as one of
five long-undecided NASA candidates taken through the full case process before Gaia's fourth data release.
Nothing has been submitted anywhere.*

**Ruled out as a planet on the bright star. Most likely a pair of stars, probably the faint companion 0.6
arcseconds away.**

TOI-2265.01 has been a NASA planet candidate since September 2020: a dip of about 0.025% every 0.83 days on a
bright (TESS magnitude 9.1) Sun-like star, about 2.5 Earth radii if it were a planet. NASA's team noted at the time
that the star's light also rises and falls in step with the dips. Follow-up since then (ground photometry, 17
spectra, sharp images) has not settled it, and nothing has been published.

## What we found, in plain words

1. **Our toolkit does not find the dip on its own.** DIPLO 0.2.0 reads the 10-minute TESS-SPOC light curves; in
   those the dip is only 131 ± 23 ppm and the search does not pick it out (strongest peaks 18.2 and 1.58 days, both
   below this star's chance level). [diplo-run/REPORT.md](diplo-run/REPORT.md). NASA found it in the 2-minute
   light curves, so every test below uses those, at NASA's period.
2. **The dip is there in the 2-minute data:** about 200 ppm (201 ± 26), in each of sectors 24, 25 (2020) and 51
   (2022), lasting about 28 minutes. Odd and even dips are the same once the star's brightness waves are taken
   out (197 ± 37 and 200 ± 37 ppm), and nothing dims halfway round the 0.83-day cycle (−42 ± 25 ppm).
3. **The star has a strong 1.66-day rhythm, exactly twice the dip period.** Without detrending, the light swings
   by about 1,480 ppm (2020) and 1,030 ppm (2022) every 1.66 days, and a smaller wave (410 to 600 ppm) every 0.83
   days has its low points at the dips. The rhythm stays lined up with the dips across the two-year gap. The
   toolkit's quick test for this (G1_rot: the star's strongest cycle must not be the period, twice it or half it)
   fails: the strongest cycle is 1.656 days.
4. **The dip is far too short for a planet crossing this star.** A planet crossing the middle of a star 1.5 times
   the Sun's size on a 0.83-day orbit would take about 2.3 hours. The dip takes about 0.46 hours, a fifth of that
   (toolkit quick test G4_dur fails: 0.20, needs 0.25 to 2). Only a glancing crossing could be this short.
5. **The bright star is not the 1.66-day pair.** Gaia DR3 measured its speed 18 times over 2.5 years and it changed
   by about 3 km/s at most. A star circling it every 1.66 days would swing it by tens of km/s.
6. **A faint, redder star sits 0.58 arcseconds away** (sharp images from Palomar, Shane, WIYN and SAI, 2021 to
   2026): 2.4 magnitudes fainter at 832 nm, 1.3 magnitudes fainter at 2.2 microns, so cooler than the target. It
   gives about a tenth of the light in TESS's band, and Gaia's high RUWE (5.8) and double images (68% of scans)
   fit a bound companion.

**Our reading.** A close pair of stars on a 1.66-day orbit makes two eclipses per orbit (one dip every 0.83 days,
equal if the two stars are alike), stretches into egg shapes (a gentle wave with its low points at the eclipses)
and, if spotted, a once-per-orbit wave. Hidden in the light of a star ten times brighter, a 0.2% eclipse becomes a
200 ppm dip, and a glancing one is short. The faint companion is the most likely place for that pair. We cannot
see the stars apart in TESS's pixels, so where the dip happens is not measured.

![The dip and the brightness wave](figures/fold_and_wave.png)

*Left: the 2-minute light curve folded on 0.8296 days. Right: the light curve without detrending, folded on the
same period with the dips cut out: the wave that repeats every dip. Most of the star's variation repeats every
1.66 days, twice this period (numbers in [data/wave_coherence_2min.json](data/wave_coherence_2min.json)).*

## Key numbers

| | Value | From |
|---|---|---|
| Time between dips | 0.82959 d (ours; other cycle counts across the 2020-2022 gap, 0.82935-0.82971 d, fit almost as well); NASA 0.829408 ± 0.000037 | [data/phase_2min.json](data/phase_2min.json) |
| Dip depth | 201 ± 26 ppm (2-minute); 131 ± 23 (10-minute); NASA 255 ± 37 | [data/phase_2min.json](data/phase_2min.json), [data/phase_tess-spoc_10min.json](data/phase_tess-spoc_10min.json) |
| Dip length | 0.46 h from the toolkit's fit; about 2.3 h expected for a central crossing | [data/forced_2min.json](data/forced_2min.json) |
| Per sector | 244 ± 42 (S24), 165 ± 38 (S25), 204 ± 63 ppm (S51) | [data/phase_2min.json](data/phase_2min.json) |
| Odd / even (waves removed) | 197 ± 37 / 200 ± 37 ppm | [data/wave_coherence_2min.json](data/wave_coherence_2min.json) |
| Halfway dip | −42 ± 25 ppm | [data/phase_2min.json](data/phase_2min.json) |
| 1.66-day wave | 1,477 ± 42 ppm (S24+25), 1,029 ± 77 ppm (S51); its peak at phase 0.31 and 0.38 of the 1.66-d cycle | [data/wave_coherence_2min.json](data/wave_coherence_2min.json) |
| 0.83-day wave | 413 ± 17 ppm (S24+25), 601 ± 39 ppm (S51), low points at the dips | [data/wave_coherence_2min.json](data/wave_coherence_2min.json) |
| Strongest cycle (Lomb-Scargle) | 1.659 d over all sectors; 1.660, 1.658 and 1.648 d per sector | [data/phase_2min.json](data/phase_2min.json) |
| Gaia DR3 speed | 14.07 ± 0.26 km/s, 18 visits, robust spread 3.1 km/s | [data/gaia_dr3.json](data/gaia_dr3.json) |
| Close companion | 0.58", Δmag 3.4 (562 nm), 2.4 (832 nm), 1.3 (K) | [data/exofop_2026-12-02.json](data/exofop_2026-12-02.json) |
| Star | 5,950 K (FIES spectra), log g 4.17, about 1.5 solar radii, 152 pc (Gaia DR3 parallax 6.558 ± 0.063 mas) | [data/exofop_2026-12-02.json](data/exofop_2026-12-02.json) |

## The tests

| Test | Outcome | What we measured |
|---|---|---|
| Already known? | info | TOI-2265.01 since 2020; no other TOI, community TOI or SPOC detection at a related period; no NASA full-frame detection report |
| Search (our toolkit) | caveat | DIPLO 0.2.0 does not find it in the 10-minute light curves |
| Star's own rhythm (G1_rot) | **fail** | strongest cycle 1.656 d = 2 x the dip period |
| Dip length (G4_dur) | **fail** | 0.20 of the expected length (needs 0.25 to 2) |
| Egg-shape wave | info | 0.83-day wave of 410-600 ppm, low points at the dips (our measurement) |
| Odd/even (G1_oe) | pass | 2.1, cutoff 3; equal once the waves are removed |
| Halfway dip (G1_sec) | pass | −1.7 sigma |
| Each sector (G1_seasons) | pass | seen in all three |
| Held-out data | info (recorded only) | seen again both ways, weaker S/N 3.9 over 34 dips |
| Shape | not measured | too noisy to tell flat from V-shaped |
| Which star dims (pixels) | not measured | dip too weak in the pixels; the companion is inside one pixel anyway |
| Star size from the dip | not measured | the TESS catalogue lists no mass for this star |
| LEO-Vetter | not measured | needs the star's mass |
| TRICERATOPS | not measured | 20 runs, identical answers with every scenario equally likely (see below) |
| Gaia flags | info | RUWE 5.8, double images in 68% of scans; no orbit, no eclipsing-binary listing; speed spread 0.9 km/s by the toolkit's measure, 3.1 km/s robust spread |

Under the project's rules (rules/gauntlet.yaml) a failed quick test rules a signal out, so this case is **Ruled
out** as a planet on the bright star.

### TRICERATOPS

Twenty runs with DIPLO 0.2.0's setup (deep_tests_v8) gave FPP 0.857 and NFPP 0.286 every time, exactly, with each
of its 21 scenarios given the same probability (1/21). That is what TRICERATOPS returns when its likelihoods carry
no information; the most likely cause is the missing star mass in the TESS catalogue. A first attempt the same day
stopped on an archive error ("connection reset"). We count both as **not measured** and quote no false-positive
probability. Runs: [data/forced_2min.json](data/forced_2min.json),
[data/forced_2min_try1_triceratops_archive_error.json](data/forced_2min_try1_triceratops_archive_error.json).

## How this was made

- `diplo TIC310231275 --period 0.8294 --config rules/tt-full.yaml` (DIPLO 0.2.0, periodic_gates_v7, deep_tests_v8):
  "not found". Output in [diplo-run/](diplo-run/).
- [scripts/phase.py](scripts/phase.py): the dip at a fixed period, a period scan near NASA's period, the brightness
  waves and Lomb-Scargle, on the 2-minute SPOC light curves (and on the 10-minute ones for comparison).
- [scripts/coherence.py](scripts/coherence.py): the 1.66-day wave fitted sector by sector, and the odd and even
  dips after the waves are removed.
- [scripts/forced.py](scripts/forced.py): the toolkit's own quick tests, deep tests and TRICERATOPS
  (`pipeline.deep_periodic`, `run_triceratops=True`) on the 2-minute light curves, with the signal fixed at the
  period from phase.py. The toolkit's `vet.refine` is replaced by that fixed signal, because it otherwise jumps to
  a stronger noise peak (4.15 or 1.38 days). Nothing else is changed; no cutoff is changed.
- Light curves through the shared cache (lccache): SPOC 2-minute and TESS-SPOC 10-minute, sectors 24, 25 and 51
  (TESS has not observed the star since).
- Catalogues: TOI and CTOI lists fetched 1 Dec 2026 07:17 UTC; TCE file 26 Nov 2026; NASA confirmed planets 1 Dec
  2026 22:49 UTC (from the toolkit's known-list cache).

## What Gaia DR4 would need to show

Gaia DR4 (expected 2 December 2026, about 3 AM Pacific) should publish, for every star, the measurements behind
DR3's averages: speeds visit by visit, brightness scan by scan (G, BP and RP) and positions scan by scan. For this
star that gives three direct checks of our reading:

1. **The bright star's speed stays flat.** DR3's robust spread is 3.1 km/s over 18 visits. If DR4's visits,
   folded on 1.659 or 0.8296 days, show no swing bigger than about 5 km/s from end to end, nothing as heavy as a
   star (or a brown dwarf of more than about 20 Jupiter masses) circles the bright star on those periods, which
   supports the companion as the pair. A swing of tens of km/s on 1.659 days would mean the bright star is itself
   in the pair; it would still not be a planet.
2. **The 1.66-day wave is redder than the bright star.** If the wave comes from the cooler companion, it should
   be about 2 to 3 times stronger in Gaia's red (RP) band than in its blue (BP) band, because the companion gives
   about 10% of the red light but only about 4% of the blue. A wave of the same strength in both bands would put it
   on the bright star and reopen the question of where the dip happens. At a total of about 0.1-0.15%, the wave is
   near Gaia's per-scan precision for a star this bright, so this may come back unmeasured.
3. **The companion as its own source.** DR3 saw a double image in 68% of its scans but listed one source. If DR4
   lists the companion separately with its own brightness scans, a 1.66-day rhythm there (with dips every 0.83 days
   of a few tenths of a percent) would settle it directly. DR4's positions may also show the pair's slow orbit
   (at 152 parsecs, 0.58" is about 90 au, an orbit of centuries) as a curve or acceleration.

What would change our mind: a flat speed, a wave of the same colour as the bright star, and a quiet companion in
DR4 would leave the rhythm unexplained and the bright star as the host; even then the dip's short length and its
lock to the star's rhythm argue against a planet.

## Caveats

- The toolkit itself stops at "not found"; everything after that is by hand with its functions and frozen cutoffs,
  on light curves (2-minute) the toolkit does not yet read (planned for DIPLO 0.7).
- The period is not unique across the 2020-2022 gap; the rhythm matches twice any of the candidate periods.
- Which star dims is not measured.
- The TESS catalogue gives 88 parsecs (Gaia DR2); Gaia DR3 gives 152. We use DR3; the companion probably upset DR2.
- Ground photometry on ExoFOP (LCO, March 2021) did not see the dip; its precision (about 1 ppt) was four times
  too coarse, so that is not a result either way.

## Earlier work

ExoFOP lists 3 ground light curves, 17 spectra (16 NOT/FIES, 1 TRES) and 12 sharp images; none of the spectra's
speed results are public. Fetherolf et al. (2023) list the star as a 0.826-day, 411 ppm single-sine variable in
sector 25, which matches the 0.83-day wave here. ADS full text has no paper naming TOI-2265 or the TIC number.
Look-up: [literature/literature_lookup.json](literature/literature_lookup.json).
