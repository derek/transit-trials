# CTOI draft: TIC 38699429.01

Prepared 2026-11-25 for Derek. Updated the same day after checking ExoFOP's submission guidelines. Nothing has been submitted.

## Important: ExoFOP only accepts published candidates
Checked against ExoFOP's guidelines (exofop.ipac.caltech.edu/tess/candidate_help.php) on 2026-11-25:
- **A peer-reviewed paper is required.** Community candidates must be published in a refereed journal before upload, and the paper's URL is a required field.
- **A short AAS Research Note won't work either.** An RNAAS note is allowed only if the search method was already published in a refereed paper. RNAAS also no longer accepts notes that use open data and standard tools to find transit candidates in TESS or Kepler data, which describes this work.
- **Upload access needs approval first,** through the "Published Candidate Upload Request" form.

So this entry **cannot be submitted yet**. The values below are what the form will need once a paper exists, or what to hand a professional collaborator.

Realistic routes:
1. **Contact the ExoFOP / TESS team** (the contact address is on the guidelines page) and ask whether an unpublished, well-vetted candidate around a faint M dwarf can be passed to the TOI working group.
2. **Bring in a professional collaborator,** such as an M-dwarf transit team, who could confirm it and include it in a refereed paper, with Derek credited.
3. **Write a refereed paper ourselves** (for example in AJ or MNRAS). This is the most work, and journals will expect AI use to be disclosed.

## Form requirements when it can be submitted
- **Candidate number:** TIC 38699429.01, picked from the form's dropdown (the next free number for that star).
- **Discovery source:** TESS (the default).
- **Candidate name (optional):** any team label. No "b" until the planet is confirmed in a refereed paper.
- **Disposition:** PC.
- **Fields needed for the TOI working group to consider it:** period, epoch (BJD), depth (ppm) **and** duration, all greater than zero. All four are below.
- **Tag:** required; create one when uploading.
- **Paper URL:** required.
- **Note:** required (draft below).
- **Supporting material:** upload the light-curve figure to the star's ExoFOP page with the same tag, or the candidate may be removed.
- **Duplicate check:** already done. There is no TOI, CTOI or known planet on this star, and no known signal at a related period.
- **Fixed once created:** the initial parameters can't be changed later; you can only add new parameter sets.

## Values for the form

| Field | Value |
|---|---|
| TIC ID | 38699429 |
| Candidate (CTOI) number | 38699429.01 |
| Discovery data source | TESS (TESS-SPOC FFI light curves, sectors 1–69) |
| User disposition | PC (planet candidate) |
| Transit epoch (BJD_TDB) | 2458329.5262 ± 0.0022 |
| Period (days) | 11.718181 ± 0.000018 |
| Depth (ppm) | 24000 ± 1400 |
| Duration (hours, first to fourth contact) | 1.40 ± 0.09 |
| Rp/R* | 0.156 ± 0.009 (grazing solutions push the upper tail higher) |
| a/R* | 64 ± 10 |
| Impact parameter | 0.6 ± 0.3 |
| Planet radius (R⊕) | 2.8 ± 0.3 |
| Equilibrium temperature (K) | 250 ± 20 (zero albedo, full heat redistribution) |
| Insolation (Earth = 1) | 0.7 ± 0.2 |
| Stellar Teff (K) | 2914 (TIC v8.2) |
| Stellar radius (R☉) | 0.166 (TIC v8.2) |
| Stellar distance (pc) | 57.4 (Gaia DR3) |

## Note for the "Notes" field (about 1,000 characters)

New candidate from a multi-sector box-least-squares search of TESS-SPOC FFI light curves of 4,028 M dwarfs in the CVZs (S1–S69). 60 transits in S1–S69. Pixel-level PSF fit of the difference image (TESScut, 45 sectors) puts the signal on the target at 18.9 sigma; Gaia neighbours at 41–48" show no signal. Odd/even depths agree (0.6 sigma), there is no secondary eclipse, and the transit-derived stellar density (36 +21/−18 g/cm3) matches the TIC value (42 g/cm3). The ephemeris, fixed on 2018–2023 data, predicts the transits in independent TESScut photometry of S87–S98 (Dec 2024 – Jan 2026), depth 2.46 ± 0.13%. Gaia DR3 RUWE 1.09, no NSS solution. Not in the 2-min SPOC TCE lists (sectors 1–108); the TESS-SPOC FFI multi-sector search of S56–S69 reported a TCE at this period (P = 11.71829 d, MES 11.9, DV report 2024-09-14); not a TOI. Would be a ~2.8 Re sub-Neptune receiving ~0.7 S_Earth around an M5V star. Analysis performed with an AI assistant (Claude, Anthropic); scripts available on request.

## Caveats to keep in mind
- These are a photometric candidate's parameters. They are not a confirmed planet's.
- Rp/R* and b are correlated in the fit. If you're asked, the depth and period are the most robust numbers.
- Stellar parameters come from the TIC and were not re-derived.
