# TIC 93622019.01 (Gaia DR3 5345417757181174144)

**Status:** Survives every test we can run. A candidate from Gaia's own list, not a NASA candidate, not confirmed. Data archived on Zenodo (30 Nov 2026); not submitted to ExoFOP or a journal.

**Who found what:** Gaia DR3 first listed this star as a possible transit host (Panahi et al. 2022, a catalogue
of Gaia candidates, not a planet paper). An automated search of TESS's first year, DTARPS-S, had also already seen
the TESS dips: it lists the star at 2.1156 days among 7,377 unvetted signals (Melton et al. 2024, AJ 167, 202).
That team's own vetting did not keep it in their catalogue of 462 candidates (AJ 167, 203), and the paper does not
say which check removed it. What this project adds is the period from six TESS sectors and the vetting tests. As far
as we found (checked again 2 Dec 2026), no paper has put it forward as a vetted planet candidate.

Gaia flagged this star as dipping every 2.83 days. TESS shows the dip clearly, 1.08% deep, but every 2.1239 days:
Gaia's sparse sampling picked a wrong alias (2.83 is 4/3 of 2.12). It is not a NASA candidate and not on SPOC's own
list.

If the dip is on this star, the body crossing it is about 13-16 Earth radii (1.2-1.4 times Jupiter). That is too
big for our small-planet gates, which reject anything over 8 Earth radii. Judged with the giant-planet gate set
(`giant_gates_v1`, 8-22.4 Earth radii, 27 Nov) it passes every cheap check, so it now **survives** as a candidate.
Everything else came back clean too: no second eclipse, equal odd and even dips, a dip shape
that matches the star's density and rules out a large eclipsing body, the dip on the right star in the pixels, no
Gaia sign of a companion, and LEO-Vetter raises no flag. Something this big could be a hot Jupiter, a brown dwarf or
a small star; only radial-velocity measurements can tell them apart.

## Numbers

- **Period:** 2.12390 days (Gaia listed 2.8317, an alias) (source: `searches/TTS-0041/data/deep_info/93622019.json`)
- **Dip depth:** 10,760 ± 190 ppm (1.08%) in QLP light curves over 760 days, 18 dips (source: `searches/TTS-0041/data/deep_info/93622019.json`)
- **Dip length:** 2.9 hours (fit) (source: `searches/TTS-0041/data/deep_info/93622019.json`)
- **Size if on the star:** about 13.5 Earth radii with our star size (1.22 solar radii); about 15.7 with Gaia's (1.41) (radius ratio 0.102 ± 0.002) (source: `searches/TTS-0041/data/deep_info/93622019.json`)
- **Star:** F-type, 6,100-6,500 K, about 590 parsecs, TESS magnitude 12.2 (source: `searches/TTS-0041/data/sample_known.csv`)
- **TRICERATOPS FPP:** mean 0.025 over 20 runs (range 0.014 to 0.033); NFPP about 0 (source: `searches/TTS-0041/data/deep_info/93622019_triceratops_20runs_2026-11-28.json`)
- **Search score:** SDE 145 (cutoff 12.0; best upside-down signal 10.1) (source: `searches/TTS-0041/numbers.json`)

## Tests

| Test | Outcome | What was measured |
| --- | --- | --- |
| known | info | Not a TOI or CTOI, not a NASA confirmed planet, not in T16, no SPOC detection (lists fetched 26-27 Nov 2026). Listed by Gaia DR3 as a transit candidate. Listed at 2.1156 days among the 7,377 unvetted DTARPS-S signals (Melton et al. 2024, AJ 167, 202), but not in that team's vetted catalogue (AJ 167, 203); found 2 Dec 2026. |
| null_run | pass | Search score 145 against a cutoff of 12.0; no upside-down light curve in this sample passed the other gates above 10.1. |
| independent | pass | Gaia saw the same dips with a different instrument (11.9 mmag, at an alias of the TESS period). |
| odd_even | pass | Odd dips 10,810 ± 270 ppm, even dips 11,130 ± 280 ppm: 0.3 sigma apart. |
| secondary | pass | Nothing half-way between dips: 33 ± 192 ppm. |
| seasons | pass | Seen in both observing seasons (signal-to-noise 30.7 and 47.3). |
| rotation | pass | No spin cycle at the dip period or a multiple of it (starspot-echo gate passed). |
| density | pass | The dip's shape implies a star of density 0.64 ± 0.08 solar; we measure 0.74 ± 0.10 from Gaia. Not grazing (impact parameter 0.22). |
| shape | pass | A large eclipsing body (radius ratio 0.3 or more) fits worse by Δχ² 25 or more; the dip has a flat bottom. |
| pixels | pass | In the TESS images (6 sectors) the target is the best source of the dip; the next-best star fits worse by Δχ² 26. |
| faint_neighbour | pass | 12 catalogued stars are bright enough to cause the dip if they were eclipsed; the pixels exclude all of them. |
| aperture | unmeasured | The aperture-size test could not tell on-target from one pixel away (recorded only). |
| second_vetter | pass | LEO-Vetter raises no false-alarm or false-positive flag. |
| fpp | caveat | TRICERATOPS FPP 0.025 as the mean of 20 runs (range 0.014 to 0.033), above the 0.015 validation line; chance of a nearby star causing it about zero (NFPP below 1e-40). Re-run on 28 Nov 2026 (UTC) with the final fit and the background-star scenarios included; three earlier runs (0.022, 0.036, 0.062) are replaced. |
| companion | pass | Gaia RUWE 0.90, no orbit, acceleration or eclipse solution. |
| gaia_rv_scatter | pass | Gaia's measured speed scatters by 7.0 km/s; the cutoff is 8.4 km/s. |
| gaia_eb_neighbour | pass | One Gaia eclipsing binary within 2 arcminutes, not at this period. |

## Caveats

- The TRICERATOPS score (FPP 0.025, mean of 20 runs) is above the 0.015 line for statistical validation, so this is not a validated planet. Almost all of the 2.5% is the chance of an eclipsing pair of stars at this position.
- Surviving our tests does not make it a planet. A giant planet, a brown dwarf and a small star are the same size; only radial-velocity measurements can tell them apart.
- Too big for our small-planet gates (8 Earth radii limit); judged with `giant_gates_v1` instead.
- Our star size (1.22 solar radii, 6,500 K) and Gaia's (1.41, 6,075 K) disagree by 14%, so the companion's size is uncertain by about as much.
- QLP light curves only (no SPOC light curve). The TIC lists 19% extra light from neighbours; if QLP does not remove it, the dip and the size are somewhat larger.

## Next steps

- Radial velocities: a hot Jupiter makes the star wobble by tens of metres per second, a small star by kilometres per second.
- Re-run TRICERATOPS when new sectors arrive.
- We send nothing to ExoFOP or anyone else without Derek's go-ahead.

## Archived record
The light curve, transit fit, vetting-test results, false-positive scores and the 28 Nov predictions were archived on Zenodo on 30 Nov 2026, two days before Gaia DR4: https://doi.org/10.5281/zenodo.24694981 (version 1.0). Derek Gathright published it.

Found by the search `searches/TTS-0041/` (see its README for every step and how to re-run it).
