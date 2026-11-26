# TIC 193980106: a single-transit warm-Saturn candidate (TESS sector 83)

**Status (2026-11-26): candidate, not confirmed. Not submitted anywhere.**

## In plain words
A Sun-like star 141 pc away dimmed by 0.68% for 8.8 hours once (22 Sep 2024, TESS sector 83) and never
again in nine sectors. If it is a planet, it is Saturn-sized (8.5 Earth radii) on a roughly 120-170 day
orbit (circular-orbit estimate from the transit shape and our own measurement of the star's density).

## How it was found
Single-event search of 12,820 Sun-like dwarfs (62,898 TESS-SPOC light curves), 16 fail-closed gates, a
detection bar set by the same search on upside-down light curves (SES 30.9). It is one of 3 dips above the bar;
the other two are deep eclipsing binaries.

## Tests it passed
Second pipeline (QLP) shows the same dip; pixel host fit puts it on the target (next-best star worse by
chi2 1360; injected control recovered); no Gaia star brighter than G 18 within 30"; 11 neighbouring TESS stars
show no dip at that time; no flags, background or centroid change; no known asteroid within 3'; not a TOI,
CTOI or SPOC TCE; zero ADS hits; Gaia RUWE 0.93 and small Gaia RV scatter (brown dwarf / star disfavoured, rough).

## Open
Brown dwarf or faint companion not excluded; period unknown without a second transit. TESS revisits in
sectors 120, 121, 127, 128 (2027); Gaia DR4 (2 Dec 2026) epoch data; radial velocities would settle the mass.

## New process lesson
Asteroids passing through the background pixels make fake single dips. 63 of 67 noise-baseline events and
16 of 28 real dips above SES 12 coincided with known asteroids. New gate A1 (SkyBoT, observer TESS = C57).

Scripts, data and re-derived numbers are in this folder (scripts/, data/, numbers.md); the step-by-step gate list is in PROCESS_NOTES.md.
