# TTS-0303: Wide pairs with a measured inner orbit (triples and quadruples)

**Result: wide pairs do not carry more inner orbits than comparable unpaired stars, but pairs where both stars have an orbit are 1.3 to 1.4 times more common than chance in the slow sample under 5,000 AU, which echoes a published 2026 finding; the list gives 328 new two-orbit pairs for the Swarm work and no dark-companion lead.** Everything below uses Gaia's DR4 table of two-body orbits (`gaiadr4.nss_two_body_orbit`) as the flag for "this star has a close companion with a measured orbit". The flag is very incomplete, so shares are comparisons between like stars, never true triple fractions.

## What this is (plain words)
The Fragile pairs steps produced two clean lists of wide pairs of stars: 22,388 fast pairs (halo-like stars, step 1, TTS-0286) and 34,834 slow nearby pairs (step 3, TTS-0299). A wide pair where one star also has a measured close orbit is really a triple; where both do, a quadruple. This search counts them, compares with unpaired stars, and ties the lists to the Swarm multi-star work and to the TESS lists. The plan ([PLAN.md](PLAN.md), [PLAN_ADDENDUM_1.md](PLAN_ADDENDUM_1.md), hashes in [HASHES.txt](HASHES.txt)) was written before any orbit was matched; the addendum (quadruple excess) was written after the counts were seen but before it was computed. Derek asked for this on 9 Dec 2026.

## Counts
| | Fast pairs | Slow pairs |
|---|---|---|
| Pairs / stars | 22,388 / 44,776 | 34,834 / 69,668 |
| Stars with a Gaia two-body orbit | 2,122 (4.7%) | 5,654 (8.1%) |
| Pairs with one orbit star / both | 2,006 / 58 | 5,062 / 296 |
| If the two stars were independent, both would be | about 49 | about 229 |

Orbit types (best solution per star), fast: Orbital 1,544, OrbitalAlternative 214, AstroSpectroSB1 183, SB1 144, EclipsingBinary 25, other 12. Slow: OrbitalAlternative 3,459, Orbital 742, SB1 684, AstroSpectroSB1 547, SB2 159, EclipsingBinary 31, other 32 ([data/results.json](data/results.json)). Most "OrbitalAlternative" solutions are the weakest kind.

## Predictions, as written before looking
- **P1, pair stars have more orbits than matched unpaired stars (factor 1.2 to 3): not supported.** Slow pair stars 5,654 of 69,668 (8.12%, 95% 7.92-8.32); one unpaired control per pair star, same G magnitude (median difference 0.00001 mag) and parallax within 10%, 5,863 of 69,667 (8.42%, 8.21-8.62). The ranges overlap. Possible reason, not tested: a close companion can disturb the proper motions enough to fail the pair finder's speed-match rule, so such stars drop out of the pair list. The fast sample has no control (its star list is not on this machine): unmeasured.
- **P2, no change with separation: held for the slow sample by the written rule, with a bump.** Slow pairs above 4 arcsec: 7.9%, 8.0%, 9.2%, 8.6% in the groups under 3,000, 3,000-10,000, 10,000-30,000 and 30,000+ AU; the end groups' ranges overlap, though the 10,000-30,000 group (8.55-9.84%) is above the first (7.63-8.18%). Fast pairs: 4.9%, 4.9%, 4.8%, then 6.3% (5.3-7.5) in the widest group, whose range is clear of the first group's (4.5-5.3). The widest group is the one with the most chance pairs, so the rise is not read as physical (figure: [data/orbit_share.png](data/orbit_share.png)).
- **P3, fewer than 10 both-orbit pairs per sample: wrong** (58 and 296; see the quadruple test).
- **P4, no new dark-companion lead: held, with an unchecked leftover.** Gaia's `mass_function` column is empty for these rows, so it was computed from the spectroscopic orbit where one exists (f = 1.0361e-7 (1-e^2)^1.5 K^3 P). Fast: 467 rows with a velocity amplitude, none above 0.5 solar masses. Slow: 2,120 rows, four above 0.5: two SB2 solutions (both stars seen, so not dark), one weak single-line solution (significance 8.3, fit statistic 6.1), and one AstroSpectroSB1 star, Gaia DR4 2252484538848423040 (period 1,258 days, significance 37.6, fit statistic 1.26). SIMBAD did not answer from this machine (404), so that last star was **not** checked against the literature: unmeasured, a lead until it is. A second list (period over 1,000 days and eccentricity over 0.8) has 207 rows (83 with significance 20 or more, 40 of those with fit statistic 5 or less): [data/leads.csv](data/leads.csv); long eccentric solutions are often spurious, none was checked.

## Quadruple excess (addendum 1, exploratory)
Prior art: [Bashi, Clarke and Belokurov (MNRAS 2026, arXiv 2604.06317)](https://arxiv.org/abs/2604.06317) found, in Gaia DR3 wide binaries, that pairs where both stars are close binaries are 2.34 (+0.12 -0.11) times more common than independence gives, strong under 5,000 AU, fading to about 1 at 10,000 AU and weaker for faster stars. Here kappa = (both-orbit share) / (orbit share)^2 with DR4 orbits, pairs above 4 arcsec, 95% from 2,000 bootstrap resamples; the dotted lines in the figure are a control where each pair's second star is swapped for another pair's star of nearly the same brightness (orbit finding depends on brightness; this gives about 1.0 everywhere).

| Separation (AU) | Slow kappa (95%) | Slow shuffled | Fast kappa (95%) | Fast shuffled |
|---|---|---|---|---|
| under 3,000 | 1.33 (1.14-1.53) | 1.06 | 1.40 (0.86-1.99) | 1.10 |
| 3,000-5,000 | 1.44 (1.09-1.80) | 0.98 | 1.19 (0.61-1.83) | 1.02 |
| 5,000-10,000 | 1.25 (0.91-1.61) | 0.93 | 1.25 (0.65-1.89) | 0.96 |
| 10,000-30,000 | 1.02 (0.72-1.34) | 1.05 | 1.11 (0.44-1.91) | 0.95 |
| 30,000 and wider | 1.24 (0.79-1.74) | 1.01 | 0.53 (0.0-1.32) | 0.93 |

The slow sample reproduces the published pattern in direction (excess under 5,000 AU, about 1 beyond 10,000 AU), weaker in size (our flag misses most close companions and mixes orbit types; the published number rests on a different flag and release), and it is not a brightness effect. The fast sample has too few pairs to separate from 1 (13 to 21 both-orbit pairs per group). Predicted "fast below slow": not supported (1.40 against 1.33, ranges overlap). Treat this as a replication check, labelled as such, not a new result.

## Cross-dataset ties
- **Swarm catalogue** (229 groups, [wide-pair-multiples](/mnt/project-files/wide-pair-multiples/)): 38 of the 229 Swarm pairs appear as pairs in the slow list and 1 in the fast list (the others are wider, farther, or closer than 3 arcsec, or fail this list's cuts; not checked one by one). Of the 296 slow both-orbit pairs, 26 contain a Swarm star; 0 of the 58 fast ones. So **270 slow and 58 fast two-orbit pairs are not in the Swarm catalogue** ([data/both_orbits_slow.csv](data/both_orbits_slow.csv), [data/both_orbits_fast.csv](data/both_orbits_fast.csv)). Swarm also uses acceleration and spectroscopic tables that this search left out, so some pairs are in Swarm for a reason not tested here. These are candidates for the Swarm scale-out, to be put through its tests (bound or not, clean-visit speed), not results.
- **TESS lists** (ExoFOP TOI and CTOI, fetched 2026-12-10 01:46 UTC, moved to epoch 2016): 250 pair stars sit within 3 arcsec of a TOI or CTOI (fast 16 TOI and 13 CTOI rows, slow 137 and 84; several stars carry more than one row). In 59 rows (50 stars), the TOI star or its pair partner has a Gaia two-body orbit ([data/toi_matches.csv](data/toi_matches.csv)). 15 rows have a partner with an orbit within 42 arcsec (two TESS pixels), where the partner could blend its eclipses into the TOI: for example TOI-1413.01 (PC, partner 12.5 arcsec, both stars with orbits), TOI-1883.01 and TOI-7265.01 (both CP) ([data/toi_blend_leads.csv](data/toi_blend_leads.csv)). A lead for the pixel test of any such candidate; this search did not run it, and none of these is a Transit Trials candidate.
- A match by position within 3 arcsec can pick the wrong star where two stars are close; the list keeps the star's Gaia id so it can be checked.

## Prior art
Triples built from resolved companions and speckle follow-up: [Hwang and others, 10,000 resolved triples from Gaia (arXiv 2506.16513)](https://arxiv.org/html/2506.16513v2) and [Exploring thousands of nearby hierarchical systems with Gaia and speckle interferometry (arXiv 2303.17620)](https://ar5iv.labs.arxiv.org/html/2303.17620); the quadruple excess above. Two web searches on 9 Dec 2026 found nothing that uses DR4 two-body orbits this way, but that is unmeasured, not proof that it is new.

## Things to know
- Orbit flags: only `nss_two_body_orbit`; the acceleration, spectroscopic and variability tables were left out (they are Swarm's wider net).
- The hidden-partner drop of the earlier steps was not applied (it would remove exactly these stars).
- Two bugs were found and fixed while running: star ids were rounded when held in float64 (control pairing and the TOI match; ids need integer arrays); the first TOI match ignored the list's sexagesimal positions. The shipped scripts and numbers are the fixed ones.
- `data/controls.csv` keeps only the two id columns (the script writes more); inputs: the pair lists of TTS-0286 and TTS-0299, the slow star list of TTS-0299 (`s01_download.py`, not committed), ESA Gaia TAP (gea.esac.esa.int; no second source was needed).
- Hunt Q-0137. Write-up by Claude (Sonnet 5.5 and Fable 5.2).

## What is here
`scripts/` (s01 orbit match and controls, s02 counts and trend, s03 positions, s04 mass function, s05 kappa, s06 shuffle, s07 TOI match, s08 figure), `data/` (results, orbits, controls, both-orbit lists, leads, TOI matches, figure).

## Suggested test improvements
- Put the 328 new two-orbit pairs through the Swarm tests (bound or not, clean-visit speed, blending cut), widest and brightest first.
- Add the acceleration and spectroscopic tables to the flag and repeat the quadruple test for a larger, less biased sample; run the fast sample with a control.
- Check the AstroSpectroSB1 star above, and the 40 long, eccentric, well-fitted solutions, against SIMBAD and the literature.
- Run the pixel test on TOI-1413.01, TOI-1883.01 and TOI-7265.01 with the partner's orbit period in mind.

Hunch: none this run.
