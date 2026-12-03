# TTS-0163: scoring the remaining Gaia DR4 forecasts

**Result: 26 more of the forecasts we wrote before Gaia DR4 are now scored: 16 came true, 6 missed and 4 could not be measured.** With the earlier ones, the 55 forecasts in [docs/gaia_dr4_predictions.md](../../docs/gaia_dr4_predictions.md) stand at 33 came true, 11 missed, 10 unmeasured and 1 still waiting (the giant-planet and brown-dwarf wobble searches, which were being rerun on 3 Dec).

This is a scoring run, not a new search. Every number below comes from [data/measured.json](data/measured.json), which `scripts/s02_measure.py` builds from the DR4 rows in `data/gaia_dr4/`.

## What was checked

- **16 eclipsing pairs with a possible third star** (Waltz, Beacon, Chorus, Glare, Huddle, Anchor, Sway, Mask, Graze, Stowaway, the five TTS-0074 leads and TIC 304862653 from TTS-0073). Gaia should see the pair's light wobble around a third star, with the period, loop size and shape we forecast.
- **9 planet candidates** (Marathon, Scorch, Solo, Pebble, Shadow, Blaze, Coinflip, Dusk, Sprint). Gaia should find no star-sized companion at the dip's period: no orbit, and no speed swing above the forecast's line.
- **The black-hole forecast**, scored from Search 4's results (discovery-gaia-dr4/blackholes/dr4_run/ in the project files).

## How

- `scripts/s01_dr4_lookup.py` reads ESA's DR4 bulk Parquet files with HTTP range reads (the archive's query service, TAP, was unreliable on 2-3 Dec). It maps each Gaia DR3 id to its DR4 id (`dr3_neighbourhood`), then reads the orbit, acceleration, speed-trend, speed-summary, multiplicity and eclipsing-binary tables. Metronome's DR4 orbit (621.8 d) comes back, as a check that the look-up works.
- Two id notes: BD+81 47 and Coinflip have new DR4 ids (5.7 and 0.5 mas from the DR3 position, both "probable match"). Mask (TOI-924) keeps its DR3 id, but the neighbourhood table marks it as not a probable match, because it skipped the proper-motion correction. The 80 mas offset is the star's own motion over 1.5 years (53 mas a year), and the brightness matches to 0.01 mag, so it is the same star (`data/gaia_dr4/mask_*.csv`).
- DR4 does not publish dated speeds: ESA's data service has no epoch-velocity download, only spectra. So the planet speed test uses each star's summary scatter (the count, spread and typical error of its Gaia speeds). We ask how big a swing could hide in that scatter, at 95% confidence, at the dip's period and twice it. The method is the same as [cases/TTC-0039/gaia_dr4/kcap.py](../../cases/TTC-0039/gaia_dr4/kcap.py), and the result is quoted as a range: with the published error as the noise, and with no noise. When that limit is above the forecast's line, the swing is recorded as not measured. Without dates, extra scatter can't be tied to a period.
- A result counts as a miss when it falls clearly outside the forecast range, more than about two errors away, as in earlier scoring (Carousel missed, Jitter held).
- `scripts/s03_record.py` writes one verdicts row per star (`gaia.dr4_orbit_forecast` or `gaia.dr4_rv_swing`), run `2026-12-03_tts0163-dr4-forecast-scoring_1a1ff9`.

## Things worth a closer look

- **Blaze (TOI-7737.01):** Gaia's speeds vary far more than their noise (spread 19.7 km/s against 5.9), and DR4 fits a curved path (acceleration, significance 10.7). Something is orbiting this star. Without dated speeds we can't say if it is at the dip's 6.17-day period.
- **Shadow (TOI-7879.01):** the speeds also vary more than their noise (16.7 against 6.3 km/s, robust spread 9.1). There is no orbit or curved path.
- **Chorus:** the orbit period is right, but the loop is 0.81 mas, a quarter of the smallest forecast. By the forecast's own reading, the third star is nearly as bright as the pair, which the eclipse fit should now account for.
- **Waltz:** the period, loop size and tilt match, but the eccentricity is 0.50 ± 0.07 against 0.27-0.32. The model's hold-out test had already missed (see the case page).

## Limits

- No upside-down runs or planted fakes: this compares catalogue entries with written forecasts.
- Speeds were judged from summaries only. Dated speeds could be measured from DR4's RVS spectra (the `EPOCH_SPECTRUM_RVS` download works), but that is a new method, and it would need its own check on stars with known speeds first.
- Solo's forecast asked for dated speeds, so it stays unmeasured. The summary is reassuring: 11 speeds scatter as their noise, which limits any 118-166-day swing to 1.9-2.2 km/s.

Suggested test improvements: write one scoring rule next to every future forecast ("counts against if more than 2 errors outside the range"), so misses and holds are decided the same way each time.
