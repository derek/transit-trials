# Pan-STARRS neighbours: checked, not added (2026-11-27)

**In plain words.** Step 6 of the data-sources plan ([docs/DATA_SOURCES.md](../../docs/DATA_SOURCES.md)) was to look
in the Pan-STARRS star catalogue for faint neighbours that Gaia missed. A neighbour like that could be an eclipsing
pair whose light leaks into the target's TESS pixels and fakes a planet's dip. Before building it into the toolkit
we checked whether it would tell real planets from false alarms at all. **It doesn't, so it is not added.**

**The check.** We took 300 TOIs whose fate is settled (from the
[vetting-tests answer key](../vetting-tests-2026-11-26/README.md), north of dec -28 where Pan-STARRS looked, fixed
random seed): 150 confirmed or known planets and 150 false positives. For each one we listed every Pan-STARRS source
within 42 arcsec (2 TESS pixels) that was seen at least 3 times and has a "good" quality flag. We kept those with no
Gaia DR3 star within 2 arcsec, after moving Gaia's positions back to Pan-STARRS's epoch (about 2012). A source
counted if it was bright enough to make the dip. We used its z magnitude as a rough stand-in for the TESS band.

| | planets (150) | false positives (150) |
| --- | --- | --- |
| any Pan-STARRS source with no Gaia match | 150 | 149 |
| ... bright enough to make the dip | 29 | 25 |
| ... and within 6 arcsec of the target | 15 | 19 |
| ... and 6 to 42 arcsec away | 14 | 6 |

Source: [numbers.txt](numbers.txt), recomputed by `scripts/feasibility.py` from `data/feasibility.jsonl`.

**What it means.** Real planets and false positives have such "missed neighbours" about equally often. The
difference within 6 arcsec (15 vs 19) is well within chance (Fisher test p = 0.6). Nearly all the bright ones within
6 arcsec sit 2 to 5 arcsec from targets of TESS magnitude 8 to 11. Pan-STARRS saturates on stars that bright, so
these are almost certainly pieces of the target's own over-exposed image, not real stars. A test built on them would
flag about 1 in 10 real planets and catch no more false positives than chance. Fainter, real Gaia-missed sources
exist around every star, but they are far too faint to make a TESS dip.

**What we kept.** The cached look-up `lccache.ps1_cone` (MAST Pan-STARRS DR2), so a case can still look at
Pan-STARRS by hand. 2MASS was not tried separately. Its images are blurrier than Gaia's, its stars are already in the
TIC, and it saturates the same way around bright targets.

**Limits of the check.** 300 stars is a small sample. Using z as the TESS band is rough (off by up to about half a
magnitude for red stars). The far south (below dec -30) has no Pan-STARRS coverage at all.

AI assistance: designed, run and written by Claude (claude-opus-5-5) under Derek's direction.
