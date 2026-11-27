# Did NASA already detect our finds? A re-check of every case (27 Nov 2026)

## In plain words

NASA's TESS pipeline keeps two kinds of detection record. One is a set of lists that covers only the stars
observed every 2 minutes. The other is a separate report for each star searched in the full-frame images.
Until today we checked only the first kind. The referee-style review
([2026-11-27-referee-review-two-papers.md](2026-11-27-referee-review-two-papers.md)) found that the second kind
holds a detection of our planet candidate TIC 38699429.01, so this note repeats the look-up for all 22 stars
that have a case folder.

**Result: one claim needed correcting, and it is the one already found.** No other novelty claim changes.

- **TIC 38699429.01 (planet candidate):** NASA detected the same 11.72-day signal in September 2024
  (Sectors 56-69, detection strength 11.9). Our pages said NASA had never flagged it. They are corrected in
  this change. The signal is still on no candidate list (not a TOI or CTOI), so the vetting is ours, the
  detection is not.
- **TIC 193980106 (single dip), TIC 402710280.01, and the two new eclipsing binaries TIC 53820968 and
  TIC 64143368:** NASA has no full-frame detection report for these stars. Nothing changes.
- **The triple-star cases:** NASA's reports list the eclipses of the inner pair, as expected for known
  eclipsing binaries. Our claims there are about a third star found from eclipse timing, which these reports
  do not address. Two details are worth keeping:
  - TIC 300560295: NASA's report gives 10.294 days, the period our orbit model found (the 2022 catalogue
    lists twice that).
  - TIC 55369219: NASA's report gives 1.979 days, half of the 3.959 days we use. The case page already says
    catalogues list half the period and that Gaia's orbit supports the longer one.
- **TIC 278139343 (already ruled out as a background eclipsing binary):** NASA's full-frame search also
  flagged the 6.20-day signal (strength 7.4). Our page already said NASA had flagged it once in 2021.

## Every star

Periods in days; MES is NASA's detection strength (7.1 is their threshold). "None" means MAST holds no
TESS-SPOC full-frame detection report for the star. Source for every row:
[data/ffi_tce_all_cases_2026-11-27.json](data/ffi_tce_all_cases_2026-11-27.json), fetched 2026-11-27 10:34 to 10:37 UTC.

| Star | Our case | Our period | NASA full-frame report (Sectors 56-69) | Same signal? |
|---|---|---|---|---|
| TIC 38699429 | planet candidate, ours | 11.718 | 11.71829, MES 11.9 | yes |
| TIC 193980106 | single dip, ours | none (one dip) | none | no report |
| TIC 402710280 | planet candidate, external | see case | none | no report |
| TIC 4206066 | lead, external (TOI-7930) | see case | none | no report |
| TIC 53820968 | eclipsing binary, ours | 4.992 | none | no report |
| TIC 64143368 | eclipsing binary, ours | 6.620 | none | no report |
| TIC 300560295 | triple star, ours | 10.294 | 10.29405 (MES 401) and 10.29398 (MES 89) | yes, inner pair |
| TIC 55369219 | triple star, ours | 3.959 | 1.97946, MES 3916 | yes, at half our period |
| TIC 167208380 | triple star, ours | 18.32 | 18.32209 (MES 207) and 18.31941 (MES 15) | yes, inner pair |
| TIC 167304040 | triple-star lead, ours | 5.819 | 5.81903 (MES 3213) and 5.81892 (MES 2434) | yes, inner pair |
| TIC 350132371 | TOI-1425.01, timing lead | 1.032 | 1.03183, MES 205 | yes |
| TIC 382068562 | TOI-924.01, timing lead | 12.127 | 12.127, MES 119 | yes |
| TIC 237926599 | TOI-7879.01, lead | 11.1827 | 11.18178, MES 8.5 | yes |
| TIC 278139343 | ruled out, ours | 6.2016 | 6.20035, MES 7.4 | yes |
| TIC 25154148, 45636452, 177037840, 235057120, 238334463, 279475441, 307036187, 384482338 | NASA candidates we re-tested | see cases | none | no report |

Two reports on one star at nearly the same period are the two eclipses of a binary, listed separately.

## Limits of this check

- Only multi-sector reports for Sectors 56-69 exist for these stars. NASA's full-frame search covers stars
  within 100 parsecs or brighter than TESS magnitude 13.5, so "no report" for a fainter, more distant star
  means "not searched", not "searched and nothing found".
- A NASA detection is not a judgement. It says the pipeline saw a repeating dip; it does not say what causes it.

## What changes in the process

The look-up becomes a standard information-only step in the toolkit's deep stage (`known.ffi_tce`), in the
toolkit change that follows this one. The rulebook line is: before writing that NASA did not detect a signal,
check both lists.
