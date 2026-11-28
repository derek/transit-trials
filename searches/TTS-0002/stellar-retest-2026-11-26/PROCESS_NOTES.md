# Process notes: re-test of stellar finds (26 Nov 2026)

New or changed steps, written so they can go into the transit-trial guide. Each line says what to do, and why.

## Timing wobbles (eclipse timing variations, ETV)

1. **Re-centred timing windows (changed).** Fit each eclipse in a window centred on its own previous time estimate (3 passes), and build the eclipse template from eclipses aligned on their measured times. *Why:* fixed windows on a linear ephemeris clip eclipses that have moved by a sizeable fraction of their half-width (EBLM J0629-67 moves by up to 2 h). Check: results must not change when the window is widened (tested 0.114, 0.15, 0.18 d: O-C changed by under 3 min out of 127). Code: `etv2.measure_rc`.
2. **Noise/starspot baseline from the star's own light curve (new).** Copy the star's real eclipse template into its own light curve at 12 phases where nothing happens (at least 3 half-widths plus the largest O-C away from any real eclipse), on a strictly linear ephemeris, and run the identical pipeline. The largest peak-to-peak O-C from these runs is the noise ceiling. *Cutoff:* call a wobble real only if it is at least 5× that ceiling. Code: `inj.py`.
3. **Hidden-signal recovery (new).** Inject the best-fit wobble at 1×, 0.5× and 0.25× into the fake eclipses at 3 phases; require the amplitude and outer period to come back. If the period does not come back (outer orbit longer than the baseline), report only "a real curvature in the timing", never a period or mass.
4. **Pure-noise run (new).** Template eclipses + Gaussian noise at the quoted errors, same timestamps, 3 seeds: must give a flat O-C.
5. **Primary/secondary average (changed).** With both eclipses, fit the per-sector average of the primary and secondary O-C (a third star moves both the same way) and track half their difference (apsidal motion moves them oppositely). Report both.
6. **Physics sanity check (new).** From the light-travel fit compute the minimum third mass for a sensible inner-pair mass, and compare (a) with the system's Gaia luminosity and (b) with the size of the direct gravitational term, about (3/2π)(m3/M)P1²/P2. If (a) conflicts or (b) is comparable to the amplitude, do not quote a light-travel mass; say a photodynamical model is needed.
7. **Independent support from Gaia (new).** Check `nss_acceleration_astro` and `nss_two_body_orbit` for the target. An acceleration solution is independent evidence for a long-period companion. A Gaia orbit whose period doesn't match the eclipses (TIC 167304040: 0.756 d) is flagged, not used.

## Is it on the right star? (every candidate)

8. **Per-sector difference image + every Gaia source tested (new form).** TESScut 15×15, per-pixel median-filter detrend with eclipses masked (use the measured eclipse times, not a linear ephemeris, for big-ETV stars), in-minus-out image, pixel errors from 60 random out-of-eclipse sets of the same size (captures red noise). Gaussian PSF with width and pointing fitted to the out-of-eclipse image using Gaia fluxes. Then (a) free-position fit → offset in arcsec; (b) every Gaia source within 100" as sole source → chi² summed over sectors; (c) when a bright neighbour is near, a joint fit of the target plus all sources within 3 mag. Code: `pixel.py`.
9. **Faint-neighbour limit (new).** A source can only cause the dip if its own flux is at least the flux lost: Δmag_max = −2.5 log10(lost flux / target flux). Report how many Gaia sources within 100" are bright enough, and show each is rejected. Below Gaia's resolution (~1"), check `ipd_frac_multi_peak` and RUWE for an unresolved companion and say so.
10. **Read NASA's own centroid (new).** In the SPOC TCE tables, `tce_dicco_msky` is NASA's difference-image offset from the star the TCE is on. If a TCE sits on a neighbour, an offset equal to the distance to our star is independent confirmation (TIC 53820968: 61.7 ± 2.5" vs 62").

## Stars vs eclipse shapes (eclipsing binaries)

11. **Gaia + 2MASS star parameters (new).** Teff from de-reddened BP−RP and J−K on the Mamajek dwarf sequence (averaged), luminosity from G, parallax and the Andrae+2018 bolometric correction, masses from the same sequence.
12. **Two-sphere eclipse fit (new).** Quadratic limb darkening, Keplerian orbit, free (R1+R2)/a, k, cos i, surface-brightness ratio, third light (absorbs contamination), e cos ω and e sin ω when eccentric. Each eclipse normalised by a line fitted to its own flanks. Combine with Kepler's law and the masses to get R1, R2, then the predicted luminosity; it must match Gaia's within uncertainties (here 0.85 and 0.98). For grazing eclipses only the size sum is reliable (k and third light trade off). Code: `ebfit.py`, `stellar.py`.
13. **Clip gross outliers first.** The single-pixel series for TIC 64143368 contains spikes up to 140× the median; the first fit failed silently (χ²r ~ 10¹⁰). Check χ²r before using any fit.

## Cross-matching (do it early)

14. **SPOC TCEs:** all bulk `dvr-tcestats` lists (133 files, 342,199 TCEs), matched by TIC id for target and bright neighbours, and by period (×½, ×2, ×⅓, ×3) for any TIC within 1°. Code: `tce.py`.
15. **ADS:** every name (TIC, Gaia DR3, Tycho, 2MASS, HD, survey names) in full/abs/title, sorted newest first. Code: `litcheck.py`. **SIMBAD** identifiers and full bibliography, then read the abstracts of any timing/orbit papers (here Kim+2018, Tang+2025). **VSX** (HEASARC TAP `aavsovsx`) and the ExoFOP **TOI** and **CTOI** lists.

## Data access notes

- HEASARC TAP rejects `FORMAT=csv` and `text/csv`; use the default VOTable and parse it with astropy.
- The Heidelberg Gaia TAP has no `radius_gspphot` column.
- A shared light-curve cache now exists at `/mnt/project-files/shared-data` (`import lccache as lc`). This re-test downloaded its own copies before the cache existed; next time, use the cache first and record `lc.FetchError` as unmeasured.
- Runtime: the LTTE fit grid dominates (about 1 min per fit with 4 jobs on 4 cores). 12 outer periods × 2 eccentricities × 2 ω × 2 phases is enough.
