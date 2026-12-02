# Carousel (TTC-0006, TIC 300560295) against Gaia DR4, 2 Dec 2026

**Result: Gaia DR4 publishes an orbit for Carousel's third star that matches our pre-release forecast in period, size and shape, but its speed swing is smaller than forecast.**

DR4 source 5268829762908402560. Forecast archived on Zenodo 30 Nov (10.5281/zenodo.24675348).

| | Forecast (95%) | DR4 position+speed orbit | DR4 position-only orbit |
|---|---|---|---|
| Period | 2,117-2,138 d (5.79-5.85 yr) | 2,135 ± 25 d (0.3σ) | 2,071 ± 53 d (1.0σ) |
| Eccentricity | 0.080-0.094 | 0.093 ± 0.005 (0.9σ) | 0.098 ± 0.006 (1.6σ) |
| Tilt | 108.0-108.9° | 109.07 ± 0.17° (2.2σ) | 109.62 ± 0.40° (2.5σ) |
| Loop size a0 | 6.6-7.5 mas | n/a | 6.88 ± 0.29 mas (inside) |
| Closest approach | mid-July 2022 | one orbit earlier, 0.7σ | 1.1σ |
| Swing K (P5) | 11.1-11.9 km/s | 8.48 ± 0.59 km/s (**missed**, >4σ) | (SB1 alone: 8.03 ± 0.76) |

(Closest-approach times assume DR4's `t_periastron` counts from J2017.5. Node not compared: eclipses can't fix it.)
Gaia's own mass estimate (`nss_masses`): 0.92 and 0.70 Sun masses.

- **P4 (orbit): confirmed** in period, loop size, eccentricity and timing; the tilt is about 1° beyond the range.
- **P5 (swing): missed.** Possible reason, not tested: the two eclipsing stars' blended lines pull Gaia's speeds down.
  Otherwise the model's masses are too high.
- **Frozen test N6:** deep eclipse passes marginally (1.49% vs a model depth of 1.59% for that date, 3.2σ);
  shallow eclipse unmeasured (model depth zero then). The exploratory model-timed back-cast of Gaia-era eclipses
  is consistent but weak (`carousel_backcast_matches.csv`), reported separately, never in place of N6.
- Verdict unchanged (triple-star candidate). **Zenodo: worth a v1.1** recording the blind orbit match and the swing miss.

Files here (copied from the project files): `carousel_compare.txt`, `t_nss_two_body_orbit.csv`, `t_rvs_two_body_orbit.csv`,
`t_nss_masses.csv`, `scripts/backcast.py`.
