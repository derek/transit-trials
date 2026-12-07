# Blind exploration of TYC 7188-1606-1 -- Stage 1 (written 2026-12-05, before any TESS or Gaia DR4 data was opened)

**Walls (the project lead, 5 Dec 2026):** no literature, no SIMBAD names or bibliography, no papers/ADS/arXiv, no web search about the star,
no VSX, no ExoFOP/TOI, no NASA planet tables, no Gaia exoplanet/BH candidate lists, no other threads' notes on it, until the project lead says so.
Allowed: TESS light curves, Gaia DR4 tables on the blindkit allow-list, TIC basics.
The star name the project lead gave (a Tycho-2 id) was turned into ids by cross-match tables only (ids in, ids out). The TIC row was read for
a few numbers, and its name columns were not printed.

## What was opened in Stage 1
Gaia DR3 gaia_source (designation column stripped), DR3 nss_two_body_orbit (no row), DR2 with RV (no row), Hipparcos (no row),
TIC basics (a few columns). Log: `access_log.jsonl`. No leak noticed: the Tycho cross-match returned only ids; Hipparcos had no row,
so no HD name or spectral type came back. One thing to mention: the TIC row has a `lumclass: DWARF` and a Teff, which are derived numbers, not names.

## What the Gaia DR3 numbers say
- Gaia DR3 5448465052078103040 = TIC 71670626. G = 10.11, BP-RP = 1.68, parallax 18.06 +/- 0.19 mas (about 55 pc).
- Absolute G about 6.4. TIC gives Teff about 4055 K (a late K dwarf) and radius 1.29 solar, mass 0.63 solar. A late-K dwarf of that colour
  should be about 0.6-1.5 magnitudes fainter. So it is **overluminous**: either a young (pre-main-sequence) star, or an unresolved
  pair of similar stars, or both.
- **RUWE 10.2** (a good single star is about 1), astrometric excess noise 1.5 mas (significance 4085), `duplicated_source = True`,
  six-parameter solution. The Gaia fit to a single moving point fits very badly. Something is moving the star's centre of light:
  an unseen orbiting companion (period roughly months to a few years), or a close pair seen blended.
- DR3 did not publish an orbit for it (`non_single_star = 0`, no nss_two_body_orbit row). DR4 has 2.5 times more data, so an orbit may now exist.
- No DR3 RV, no epoch photometry, no variability flag.

## Ranked explanations (my probabilities; they sum to 1)
1. Close pair of two stars of similar brightness (orbit of months to ~5 yr), explaining both the overluminosity and the RUWE: **45%**.
2. A young single-ish star with a low-mass companion (brown dwarf or M dwarf) pulling it: **20%**.
3. A hierarchical triple (close pair plus a wider star): **15%**.
4. Something else, mostly bad Gaia data from crowding or a neighbour (the `duplicated_source` flag is a warning): **15%**.
5. A planet-mass companion: **5%** (RUWE 10 at 55 pc means a wobble near 1 mas, a very heavy companion for a planet).

## What I expect in TESS (to be looked at in Stage 2)
- Rotational spots (a repeating brightness pattern, 0.5-15 d): 60%. Eclipses or transit-like dips from a companion: 12%.

## Predictions (machine-checkable ones are in `predictions.json`, sealed with this file)
See `predictions.json`. All are "what DR4 or TESS will show", with a probability for each. DR4 columns named before DR4 was opened.

## Plan for Stage 2
Seal -> post hash -> then: TESS light curves (SPOC/QLP) via lccache, DR4 allow-listed tables + epoch astrometry, vetting tests with fakes
and an upside-down control. Wording: lead / unvetted, pessimistic. Then "Suggested test improvements".
