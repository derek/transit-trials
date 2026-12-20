# TOI-1434.01 (TIC 138588540, case TTC-0040, "TOI-1434.01"): an Unconfirmed signal

**Result:** the dips are real, but two of the six arrive 3 to 4 hours late. Every test that folds the dips on one
steady schedule stumbles on that, so our toolkit ruled it out automatically, and we can't vet it properly yet. We call
it an **Unconfirmed signal**: something real is there, but our tests can't yet say what makes it. DIPLO's automatic
tier is Ruled out; both are recorded.

This is a NASA candidate (TOI-1434.01, listed 14 November 2019), not our find. Nothing has been sent anywhere.

## What it is

HD 102121 is a bright star a little smaller and cooler than the Sun, 123 light-years away. Every 29.87 days it dims by
about 0.07% for roughly 4 to 5 hours. If a planet is crossing it, the planet is about 2.1 times Earth's width: between
Earth and Neptune in size. NASA's TESS team flagged it in 2019. Observers have since taken 22 follow-up observations
(1 light curve, 14 spectra, 7 sharp images; ExoFOP), but it is still listed as a planet candidate. NASA's own note
says some dips sit near moments when TESS fires its thrusters, and that timing shifts might explain why the dips in
Sectors 21 and 41 seemed to be missing.

## What we found

1. **Our standard run ruled it out automatically.** DIPLO 0.2.0, with the project's full settings, folds every dip on
   one fixed schedule. Folded that way the signal scores 10.1, under this star's chance level of 12.0. One dip carries
   56% of the folded signal (the limit is 30%), and the light outside the dips scatters more than it should (3.75
   against a limit of 3). Those two checks gave the automatic tier Ruled out.
2. **Each dip on its own is clear.** We measured each of the six dips separately in NASA's 2-minute light curve.
   Sectors 14 (2019), 15 (2019) and 48 (2022) show dips of 640, 900 and 570 ppm right where NASA's schedule puts them,
   each 15 to 21 times their noise.
3. **Two dips are late.** At the scheduled times in Sectors 21 (2020) and 41 (2021) there is almost nothing. A few
   hours later there is: 810 ppm about 4.2 hours late in Sector 21, and 680 ppm about 2.9 hours late in Sector 41,
   19 and 13 times their noise. The Sector 75 dip (2024) sits in a stretch spoiled by scattered light and flagged
   frames, and that is the one carrying 56% of the fold. See `figures/each_dip.png`.
4. **The failures follow from the timing.** At NASA's schedule we also ran the deep tests and TRICERATOPS, for
   information only. The dip is flat-bottomed and small (shape test passes), the pixels put it on this star, and Gaia
   sees a single, steady star (RUWE 0.99, speeds steady to 1.2 km/s over 21 visits). But the density test fails (the
   smeared fold lasts 7.2 hours, too long for this star), LEO-Vetter flags a possible false alarm, and the held-out
   check fails (a schedule fitted to 2019-2020 finds nothing at the predicted times in 2021-2024). Each of those is
   what dips arriving hours off schedule would cause. TRICERATOPS gives a false-positive chance of 4.1% (mean of 20
   runs, range 0.002% to 31%; assumes the dip is real and a typical target), using that same smeared fold.
5. **No companion star.** Sharp images from 2020 (Gemini speckle and AstraLux) show no other star nearby, Gaia shows
   no wobble, and the star's motion is the same in Hipparcos (1991) and Gaia (2016). Gaia's catalogue of speed-standard stars (Soubiran et al.
   2018) lists 7 ground-based speeds of this star over almost four years, steady to 26 m/s. A small star on the
   29.87-day orbit would swing it by thousands of m/s, so the dip is not a star orbiting this one (archival reading
   of a published table; a faint star far behind it is not covered by this).

## Why "Unconfirmed signal" and not "Ruled out"

Our rules say Ruled out, and we keep that on the record. But every failing test assumes the dips keep a steady beat,
and two of the dips demonstrably don't. A planet whose timing is pulled around by another planet would fail these
tests in exactly this way. So would some false alarms; the tests can't tell the two apart here. That is the honest
middle: the dips are real, and we don't yet know what makes them. This is a judgement on top of the rules, not a rule
change, and the project lead can overrule it.

If the timing shifts are real, they are large (hours, on a 30-day orbit), which usually means another planet nearby
is tugging on this one. The follow-up below tested that.

## Timing follow-up: is a second planet tugging on it? (2 Dec 2026)

**Short answer:** the timing shifts are real, and NASA's second signal on this star is the same object arriving late,
not a second body. That is what a second planet tugging on this one would do. But six dips are too few to say where
that planet is, and we found no dips of its own.

1. **Each dip's time, with an error bar.** We fitted all six dips with one shared shape and a separate time for each.
   Against NASA's schedule they arrive 19 minutes early (Sector 14), 21 minutes late (15), **4 hours 10 minutes late
   (21)**, **2 hours 52 minutes late (41)**, 5 minutes late (48) and about 2.5 hours late (75, a poor dip in scattered
   light, so that time is shaky). Most errors are 3 to 4 minutes. No steady schedule fits these times: the best
   straight line misses them by up to 3 hours, about 50 times the errors. Sector 74 could not be used: in that
   sector the star sits on the detector's edge columns, which don't see the sky.
2. **NASA's 31.6-day signal is these same late dips.** It lines up exactly with the late dips in Sectors 21 and 41.
   Could those two dips be a separate object on its own steady orbit? Two dips 538 days apart fit many periods, so we
   tried all of them from 9 to 538 days: every one that predicts another dip inside the data finds nothing there.
   And at the times a steady 29.87-day orbit predicts in Sectors 21 and 41, the star hardly dims (about 100 ppm
   against about 700). So it is one object whose dips come hours late.
3. **The dip length now fits the star.** With each dip at its own time, the dip's length reads the star's density as
   2.2 times the Sun's (range 1.1-2.8), matching the 2.4 measured. The earlier density failure came from smearing the
   late dips. This is information only: our frozen density test still runs on the fold.
4. **No second planet's dips.** With TOI-1434.01's dips blanked out, the search finds nothing above this star's chance
   level (best: a 3.34-day, about 100 ppm signal at 10.0 against a cutoff of 12.0). Fake planets planted the same way
   were found at 2.5 Earth radii with 15- and 20-day orbits, but not at 45 or 60 days, and not at 1.5 Earth radii.
5. **Which orbits the timing allows.** A tug from a planet near a simple orbit ratio makes the dip times swing back
   and forth slowly. Many swing lengths fit five or six points, so the second planet could sit near 14-16 days or
   19-21 days (inside TOI-1434.01's orbit), or near 42-48 or 54-64 days (outside), among others. A transiting inside one of
   2.5 Earth radii or more would probably have shown its own dips; an outside one, or one that doesn't cross the
   star, is open.

What would settle it: more dips timed. TESS's later sectors on this star, or a ground-based telescope catching the
next dips, would show whether the times swing back and with what rhythm, which gives the second planet's period and
mass. Details and files: [searches/TTS-0138](../../searches/TTS-0138/README.md#timing-follow-up-could-a-second-planet-be-tugging-on-it-2-dec-2026).

## What Gaia DR4 would need to show

Gaia DR4 (2 December 2026) adds Gaia's dated position and speed measurements. For this star:

- **No orbit at the dip's period.** A brown dwarf (13 Jupiter masses) on the 29.87-day orbit would move the star in
  the sky by 63-68 micro-arcseconds, which Gaia can probably see for a star this bright and close. A planet of the
  expected size (about 6 Earth masses) moves it by about 0.1, far too little. An orbit at 29.87 days (or 59.74)
  would count against the planet.
- **No 29.87-day swing in the speeds.** A 13-Jupiter-mass companion would swing the speed by 0.87-0.94 km/s; a small
  star by 5.4-5.8 km/s. Gaia DR3's 21 speeds already vary by only 1.2 km/s, so a star on this orbit is already very
  unlikely. DR4's dated speeds would make that firm.
- **A slow orbit or a drift would be interesting, not bad news.** A heavier body further out could be what pulls the
  dips off schedule.

DR4 can't time the dips. Where the second planet is needs new, well-timed dips.
Numbers: `predictions/gaia_dr4.json`; the case's predictions P1-P2.

## Suggested test improvements

One, a hunch from one star: our fold-based tests have no way to handle dips that shift by hours. A timing-aware fit
(each dip with its own time) would let the density, shape and false-positive tests run on such signals. It is not
proposed as a change: one case is not a pattern (it would need a second case, a measured cost and the deep
scorecard). Motivated by TIC 138588540.

## Files

- Our run: [searches/TTS-0138/](../../searches/TTS-0138/README.md) (DIPLO report, per-dip measurements, deep tests at
  NASA's schedule, scripts).
- Literature: `literature/literature_lookup.json` (2 Dec 2026).
