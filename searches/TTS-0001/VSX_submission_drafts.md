# AAVSO VSX new-variable submission drafts, revision 3 (not submitted)

Revision 3 adds a methods note to the remarks (software, what the AI did, falsification summary, data availability). The full code and data are in `../repro/` (see its README).

Revised 2026-11-24 to follow the VSX "Submitting Variables" notice. Prepared for Derek to review and submit under his own name.

**Recommendation: submit TIC 53820968 (TYC 6534-2034-1) first.** New users may only have one submission open until one is approved,
so the first one should be the hardest to dispute:
- It is on-target and isolated: no star brighter than itself within 60". The nearest bright star (G=10.5) is 62" away, and its own TESS light curve shows only a 0.08% copy of the signal.
- It uses standard TESS-SPOC PDCSAP photometry, which VSX prefers.
- It has a ready Tycho cross-ID for the name and an APASS V magnitude.
- Its one weakness: the eclipses (0.05 mag) are below ASAS-3's noise, so the archival V data neither confirm nor contradict them.

TIC 64143368 is the more striking star, with 0.5 mag eclipses that ASAS-3 V data detect independently from 2000–2009. But it has two brighter stars within 35", needs custom deblended photometry, and is likely to draw more moderator questions. Submit it second, once the first is approved.

## How each VSX rule is handled
| VSX rule | How the drafts handle it |
|---|---|
| Gaia-based J2000 position | Gaia DR3 positions propagated to epoch J2000.0 (as VizieR's RAJ2000/DEJ2000 columns give) |
| Check the star is not already known | VSX area search (copy dated 18 Oct 2026), SIMBAD, a full VizieR sweep and ADS full text: no prior identification as a variable |
| Magnitudes preferably in V, brightest = max | V from APASS (Star 1) or a Gaia G→V conversion (Star 2), plus the eclipse amplitude measured by TESS. VSX allows a catalogue mean plus an amplitude from another band. TESS-band values given as well |
| Epoch in HJD | HJD (UTC) given; BJD_TDB is 72 s later and noted in the remarks |
| TESS: use PDCSAP | Star 1 uses PDCSAP. Star 2 cannot, because it has no SPOC light curve of its own and the eclipses are diluted in its neighbour's; the remarks explain this |
| TESS blending radius ~120" | A pixel-level (difference image) source check in every sector is described in the remarks |
| Phase plots, not raw survey data | Each upload is a phase plot: TESS in the top panel, ASAS-3 V in the bottom panel, survey marked |
| Survey ID, survey reference | ASAS IDs and references given |
| Finding chart where confusion is possible | Pan-STARRS1 charts made for both; required for Star 2 |
| Combine archival surveys | ASAS-3 V used. ASAS-SN Sky Patrol could not be downloaded from this environment. ATLAS forced photometry needs an account. ZTF saturates at these magnitudes and is near its southern limit. Derek may want to add ASAS-SN g/V from the Sky Patrol web page before submitting |

---

## Star 1 (submit first): TIC 53820968

| VSX field | Value |
|---|---|
| Primary name | TYC 6534-2034-1 |
| Other names | TIC 53820968; Gaia DR3 5608963852462065664; 2MASS J06544271-2856542; ASAS J065443-2856.9 |
| Position (J2000.0, Gaia DR3) | 06 54 42.72 −28 56 54.3 |
| Variability type | EA+ROT |
| Period | 4.992027 d (±0.000001) |
| Epoch (Min I) | HJD 2459202.2610 |
| Max | 12.20 V |
| Min | 12.25 V (Min I) |
| Min II (remarks) | 12.24 V, at phase 0.500 |
| Eclipse duration | 2.7% of period (3.2 h) |
| Spectral type | leave blank (Gaia Teff about 5,900 K) |

**Remarks (paste-ready):**
Detached eclipsing binary discovered in TESS FFI data (TESS-SPOC PDCSAP, sectors 33-34; ephemeris from 30 eclipse times in sectors 7, 33, 34, 87, 108-110, 2019-2026, O-C rms 1.0 min).
Eclipse depths 0.051 mag (Min I) and 0.045 mag (Min II, phase 0.500) in the TESS band. Max V is the APASS DR9 value (V=12.198); the minima assume the TESS amplitudes, which is reasonable because the two eclipses have nearly equal depths, implying similar components (Gaia Teff ~5900 K).
Out-of-eclipse rotational/starspot modulation of ~0.03 mag in the TESS band with a period close to the orbital period (hence ROT); the shape changes between sectors.
TESS blending check: difference images (in-eclipse minus out-of-eclipse) in all 7 sectors, on different cameras and orientations, centre within 2-5" of this star. The only bright neighbour, TIC 53820984 (G=10.5, 62"), shows a 0.08% copy of the signal from light leakage.
ASAS-3 V (ASAS J065443-2856.9, grades A/B, 2000-2009, 1004 points, scatter 0.06 mag) is too noisy to detect 0.05 mag eclipses and shows no contradicting signal.
Gaia DR3 radial-velocity amplitude 154 km/s supports a close binary.
Previously listed without a period among ~870,000 unvetted TESS candidates in Kostov et al. (2025ApJS..279...50K, Table 2).
BJD_TDB of Min I = 2459202.2618.
Methods note: analysis code was written and run by an AI assistant (Claude, Anthropic) and reviewed by the submitter; all photometry is unmodified public TESS (SPOC PDCSAP, TESScut) and ASAS-3 data. Software: Python 3.13 with astropy 8.0 (BoxLeastSquares period search, WCS), scipy 1.18 (eclipse-time fits), numpy 2.5. This star is one of 4 candidates from a search of 2,255 TESS stars; 2 were dropped as already published. It passed pixel-centroid checks in every sector, odd/even and secondary-eclipse tests, and out-of-sample eclipse prediction (2019, 2025-26 data). Code and data available on request.

**References:** 2025ApJS..279...50K (TESS Ten Thousand catalogue, Table 2); 2015JATIS...1a4003R (TESS); 2020RNAAS...4..201C (TESS-SPOC); 2023A&A...674A...1G (Gaia DR3); ASAS-3: 2002AcA....52..397P; APASS DR9: 2016yCat.2336....0H.

**Attachments (2 allowed on the form):** TIC53820968_VSX_phaseplot.png, TIC53820968_finding_chart.png

---

## Star 2 (submit after Star 1 is approved): TIC 64143368

| VSX field | Value |
|---|---|
| Primary name | Gaia DR3 5610556224480072448 (or 2MASS J07054206-2717087; check which VSX prefers) |
| Other names | TIC 64143368; 2MASS J07054206-2717087 |
| Position (J2000.0, Gaia DR3) | 07 05 42.06 −27 17 08.9 |
| Variability type | EA |
| Period | 6.620050 d (±0.000001) |
| Epoch (Min I) | HJD 2459203.9760 |
| Max | 11.85 V |
| Min | 12.38 V (Min I) |
| Min II (remarks) | 12.29 V, at phase 0.5248 |
| Eclipse duration | 3.4% of period (5.3 h), both eclipses |
| Spectral type | leave blank (Gaia Teff about 6,100 K) |

**Remarks (paste-ready):**
Detached eccentric eclipsing binary discovered in TESS FFI data. Secondary eclipse at phase 0.5248 (e cos w ~ 0.039), both eclipses of equal duration.
The star is 21" from the brighter TIC 64143376 (TYC 6531-97-1, V~10.0) and 35" from HD 53914 (see finding chart). It has no SPOC light curve of its own, and the eclipses appear diluted to ~5% in TIC 64143376's PDCSAP light curve. The plot therefore uses pixel-level photometry from TESScut cutouts.
TESS blending check: difference images in 8 sectors (7, 33, 34, 87, 88, 108-110) centre within 0-4" of this star and exclude both brighter neighbours.
Deblended depths: 38% (Min I) and 34% (Min II) in the TESS band, from the total eclipse flux in difference images divided by this star's TIC-predicted TESS flux; uncertainty about ±0.05 mag. Max V is converted from Gaia DR3 G=11.72, BP-RP=0.75 (Riello et al. 2021); the minima assume the TESS amplitudes.
Independent confirmation: ASAS-3 V photometry of the blend (ASAS J070541-2716.9, 2000-2009, 720 points), folded on the TESS ephemeris, shows primary eclipses 0.055 ± 0.014 mag deep and secondaries 0.036 ± 0.015 mag deep. A 38% eclipse of this star diluted by the V=10.0 neighbour is predicted at 0.06 mag.
Ephemeris from 26 primary eclipse times 2019-2026 (O-C rms 0.5 min). Possible slow apsidal motion: the secondary-primary phase separation grew by 0.00013 from 2019 to 2025 (~3 sigma).
Gaia DR3 radial-velocity amplitude 119 km/s.
Previously listed without a period among ~870,000 unvetted TESS candidates in Kostov et al. (2025ApJS..279...50K, Table 2), which also lists the neighbour TIC 64143376.
BJD_TDB of Min I = 2459203.9768.
Methods note: analysis code was written and run by an AI assistant (Claude, Anthropic) and reviewed by the submitter; all photometry is unmodified public TESS (TESScut pixels, deblended as described) and ASAS-3 data. Software: Python 3.13 with astropy 8.0 (BoxLeastSquares period search, WCS), scipy 1.18 (eclipse-time fits), numpy 2.5. This star is one of 4 candidates from a search of 2,255 TESS stars; 2 were dropped as already published. It passed pixel-centroid checks in every sector, odd/even and secondary-eclipse tests, and out-of-sample eclipse prediction (2019, 2025-26 data), plus ASAS-3 detection of the blend. Code and data available on request.

**References:** as Star 1, plus 2021A&A...649A...3R (Gaia G to V conversion).

**Attachments:** TIC64143368_VSX_phaseplot.png, TIC64143368_finding_chart.png
