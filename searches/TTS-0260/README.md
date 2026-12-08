# TTS-0260: Does Gaia DR4's parallax offset change our black-hole search?

**Result: if the offset found in [TTS-0255](../TTS-0255/README.md) (published parallaxes about 0.052 mas too small) also applies to the orbit parallaxes, one of our 18 stars that passed the dark-mass bar (GB1) would fall below it, and it is a Weak candidate (Gaia 5370984769776187008). Three others that would fall below were already ruled out. The three known black holes (Gaia BH1, BH2, BH3) stay above the bar. This is a sensitivity check; whether the offset applies to orbit solutions is not measured.**

Date: 8 Dec 2026. Inputs (project folder, from the 2 Dec day-one run, TTS source in `discovery-gaia-dr4/blackholes/dr4_run/`): `scored.csv`, `cheap.csv`, `tiers.csv`. No new archive query; no DIPLO code.

## Why the offset matters here
The dark-mass test GB1 uses the mass function fM = (a0 / parallax)^3 / P^2. Gaia's published parallaxes are too small by about 0.052 mas (quasar test, TTS-0255), so the true parallax is larger, fM is smaller, and the dark companion is lighter than we computed. Far, faint stars lose most: the mass function drops by (p / (p + 0.052))^3, which is 8% at 2 mas, 16% at 1 mas and 55% at 0.3 mas.

## What was done
`scripts/bh_parallax_sensitivity.py`: for the 18 stars that passed GB0 and GB1 in the day-one run, rescale the lower 2-sigma mass function (`fM_lo2s`) for a parallax shift of +0.017, +0.052 and +0.059 mas, and count how many fall below the GB1 bar. The bar is the smallest `fM_lo2s` among stars that passed (3.57); this stands in for the real bar (dark mass over 3 solar masses, which also uses the visible star's mass), so it is approximate. Output: `data/gb1_parallax_sensitivity.csv`.

## Results (from `data/gb1_parallax_sensitivity.csv`)
| Parallax shift | stars of 18 falling below the GB1 bar |
|---|---|
| +0.017 mas (the DR3 size) | 1 (already ruled out) |
| +0.052 mas (TTS-0255 quasar value) | 4 |
| +0.059 mas (bright-quasar value) | 4 |

The four at +0.052 mas:
- Gaia 5370984769776187008 (parallax 0.67 mas, fM_lo2s 4.14 to 3.31): **Weak candidate in the day-one run**. Margin gone.
- Gaia 5523827331394385536, 2164495910384216064, 5609675068989104384: already Ruled out in the day-one run.
Closest of the rest: Gaia 2047645660063606144 (Unconfirmed signal, 5.62 to 3.84 against the 3.57 bar, so it stays by 8%).
Gaia BH1 (4373465352415301632): 6.96 to 6.46; BH2 (5870569352746779008): 7.82 to 6.46; BH3 (4318465066420528000): 29.09 to 26.52; all stay above.

## What this does not tell us
- The quasar offset (-0.052 mas) was measured on the ordinary five-parameter astrometric solutions of faint blue quasars. The orbit solution fits its own parallax together with the orbit, so its offset can differ in size or sign. **Not measured.**
- The bar is approximate (see above); no tier was changed.
- Following "when in doubt, downgrade" (3 Dec 2026), Gaia 5370984769776187008 deserves a second look once a DR4 zero-point recipe exists. Flagged to Derek; nothing was edited in the verdicts table.

## Suggested test improvements
1. Make GB1 report its result at the published parallax and at the offset-corrected parallax, and tier by the worse.
2. Measure the orbit-solution offset directly: quasars with an astrometric orbit are not available, but orbit parallaxes of wide binaries with a known distance from a companion could be compared.
