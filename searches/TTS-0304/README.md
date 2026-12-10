# TTS-0304: Do Gaia DR4's own orbits match the third-star timing orbits? (Q-0119, part 1)

**Result (prediction met for the two stars that could be tested): Gaia DR4 independently lists an orbit for two of the five
eclipse-timing systems, and both periods land within 5% of the timing orbit (Chorus 1.3%, V919 Cep 4.1%). The other three have
no Gaia orbit, so they are *unmeasured*, not a pass.** Run 10 Dec 2026, about 6:40-7:05 PM Pacific on 9 Dec, hourly slot (queue
file Q-0119). Written by Claude (`claude-sonnet-5-5`), not by the Platform write-up tool.

## In plain words
A third star circling an eclipsing pair makes the pair's eclipses arrive early, then late, over and over. That gave each
system a "timing orbit". Gaia DR4 watches the same stars' positions and independently fits orbits to them. If both describe the same
third star, their orbital periods should agree. They do, for the two systems Gaia fitted.

## Prediction and rule (written before the numbers)
Prediction: at least some of the five get a Gaia orbit with period within 5% of the timing period. Match = a DR4 `Orbital`
solution with |P(Gaia) - P(timing)| <= 5% of P(timing). No DR4 orbital solution = unmeasured. Chance rate = the share of all DR4
`Orbital` solutions with periods 100-1600 d that lie within 5% of that star's period.

## Results (`data/comparison.csv`; Gaia rows `data/dr4_two_body_orbit.csv`)

| System | Timing period (TTS-0074 fit) | Gaia DR4 orbit | Difference | Chance a random Gaia orbit is this close | Verdict |
|---|---|---|---|---|---|
| Chorus, TIC 470124714 | 764.6 +- 6.5 d, e 0.18 +- 0.12 | `Orbital` 774.5 +- 4.8 d, e 0.14 (also `OrbitalAlternativeAcceleration` 772.8 d) | +9.9 d (1.3%, 1.2 sigma) | 5.5% | match |
| V919 Cep, TIC 434437489 | 681.9 +- 11.4 d, e 0.23 +- 0.08 | `Orbital` 709.8 +- 2.5 d, e 0.12 | +27.9 d (4.1%, 2.4 sigma) | 5.0% | match (loose; 2.4 sigma apart) |
| BD+81 47, TIC 396486931 | 581.2 +- 4.5 d | none (RUWE 11.4) | n/a | n/a | **unmeasured** |
| HD 210055, TIC 270204401 | 1342.1 +- 11.1 d | none (only a 4.48 d eclipsing-pair row; RUWE 5.9) | n/a | n/a | **unmeasured** |
| HD 228426, TIC 312230566 | 517.3 +- 5.0 d | none (only a 1.95 d double-lined row) | n/a | n/a | **unmeasured** |

- Chance both tested stars match by luck: 0.055 x 0.050 = 0.27% (assuming the random-orbit control, `data/control.json`:
  2,637,823 DR4 `Orbital` solutions at 100-1600 d, counts taken from the archive). With only 2 trials, the 95% range for
  "2 of 2 matched" is 34-100% (Wilson), so this is supporting evidence, not a measured hit rate.
- Source: ARI Heidelberg Gaia TAP (`gaiadr4.nss_two_body_orbit`, `nss_multiple_orbits`, `gaia_source`, `dr3_neighbourhood`); it answered every query, so ESA's copy was not needed. BD+81 47 has a different DR4 source id (572053398603065728) from its DR3 one.
- DIPLO was not needed (no light curves were searched). Timing periods are the TTS-0074 fits (`searches/TTS-0074/data/fits/`).
- The Gaia orbit is fitted to star positions and the timing orbit to eclipse times: they are independent measurements of the same kind of orbit. They agree, but this does not give the third star's mass or make it a new object.

## What was not done (unmeasured)
- The 160-period rescan for the four stars not rescanned in TTS-0074 (`period_scan.py`): not done in this run.
- Carousel, Metronome and Jitter second-orbit tests on the three-star model's leftovers: not done (needs the full three-star refit).
- Gaia DR4 acceleration solutions (the DR4 archive lists none for these five); the epoch-position fit used for Trinity (TTS-0168) was not repeated.
- TRICERATOPS: not applicable (no transit candidate).
Both are queued again.

## Hunch
Hunch: none this run.

## Suggested test improvements
none.
