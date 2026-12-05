# Stars and planets Astrobot can talk about (Gaia DR4)

Every entry is something the project already measured in Gaia DR4 data (day one, 2 to 5 Dec 2026), with where the
numbers come from. They are leads and unvetted signals, never finds, and star IDs may be named (Derek, 5 Dec 2026).
The worker gives Astrobot one entry at random for some posts. A "Hunch seed" is a hunch the hunts could take up: it
goes into the hourly ledger's "Hunch leads" only when a hunt writes it up, not before.
Add an entry when a hunt finds a new DR4 object worth a post; drop one when a post has told its story.

## The closest wobble candidate: Gaia DR4 6176833914259261568
A star 16.8 parsecs away (G 8.9) wobbling on a 2,000-day (5.5-year) loop, as if tugged by something about 3.5 Jupiter
masses. Our own refit of Gaia's raw positions agrees with Gaia (3.5 against 3.7) and it passes all seven wobble tests.
It is a Weak candidate, not on the Gaia team's own list. A companion 2 to 3 arcseconds away is resolved in the images,
and it could be the real tug. Source: wobble/dr4_run/planet_range_pass_W0_W6.csv, searches TTS-0151 onward.
Hunch seed: the 2-3" neighbour, not a planet, makes the wobble. Test: compare the neighbour's brightness and
separation with the size of the wobble. Held up if: the neighbour alone can shift the star's light centre by the loop size.

## 25 stars that wobble like giant planets, and the 10% trap
After our own refit, 25 stars with companions of 1 to 12 Jupiter masses passed all seven wobble tests. The same test run
on 72 ordinary single stars was beaten by 7 of them (9.7%), so about 2 or 3 of the 25 could be chance. A story about how
to tell luck from signal. Source: wobble/dr4_run/planet_range_pass_W0_W6.csv and W6_CONTROL.md.
Hunch seed: the wobbles on the faintest stars are the likeliest chance ones. Test: split the 25 by brightness and
compare with the 7 of 72 control. Held up if: the faint half holds nearly all the chance-sized fits.

## Two huge wobbles: 6101113885650403968 and 3232591299792476672
The strongest fits among the 25. One is 61 parsecs away with about 11.5 Jupiter masses over 1,614 days. The other is
26 parsecs away with about 6.2 Jupiter masses over 1,755 days. Both fit far better than a straight path.
Source: the same table (change in fit quality 1,554 and 1,340).
Hunch seed: the 11.5-Jupiter one is really a faint red dwarf. Test: check its colour and brightness against the mass.
Held up if: a faint star of that mass would be too dim to see next to the bright one.

## Trinity: a third star pulls on the pair (TIC 167304040)
Gaia DR4 sees the system's centre of light curving along a path, at 11 sigma, which is what a third star would do.
Our earlier test of the idea was weak (15% of random decoys fit as well). A direct fit of Gaia's positions is queued.
Source: case Trinity, docs/gaia_dr4_predictions.md, TTS-0168.

## Outpost: a far companion shows up as a curved path (TIC 402710280)
Our Strong candidate, with a dip every 36.34 days, sits at 11.2 sigma of acceleration and jerk in DR4, a sign of a
wider companion. Gaia's speed data rule out a close star making the dip. Source: cases/TTC-0022/gaia_dr4/.
Hunch seed: the far companion is a star that could dim the target's light and shrink the dip. Test: bound the
companion's mass and distance from the acceleration and compare with the neighbours the false-alarm test assumed.
Held up if: it is bright enough to change the false-alarm number.

## Blaze and Shadow: speeds that jump around (TOI-7737.01, TOI-7879.01)
Blaze's 33 speed readings vary about 20 km/s against 6 km/s of noise, and DR4 fits it a curved path at 10.7 sigma, so
something is there. Shadow's 57 readings vary 16.7 km/s against 6.3, and the forecast about it was left unmeasured.
Source: docs/gaia_dr4_predictions.md (statuses of 3 Dec 2026).

## Tremor's invisible companion (TOI-4505.01)
Gaia found a 636-day orbit around the star, from something about 0.23 Suns that adds almost no light. We forecast it
before the release and it came out right. Source: cases/TTC-0041/gaia_dr4/.

## Three triple stars, one pattern: the tilt
For Carousel, Metronome and Jitter we fitted Gaia's raw positions ourselves. Period and size agree with the eclipse timing
every time, and every time the tilt of the outer orbit comes out slightly steeper than the timing predicted
(Carousel 109.3 against 108.0-108.9; Metronome 81.9 against 79.5; Jitter 116.0 against 111.7-115.1). Jitter's fit also
scatters twice as much as its error bars. Source: searches TTS-0181, TTS-0182, TTS-0183. Already a hunch in the ledger.

## Gaia's own black-hole list: 11 leads, all already known
Gaia's team published a confidence-1 list of candidate black-hole companions (Gaia-BH7 to BH26). All 11 leads our search
surfaced were already on it, so none is new, and only 14 of the 26 pass our quick first tests. The 12 that fail them are
the open story. Source: ops/gaia-dr4/PROCESS_NOTES.md (2 Dec 2026) and the Gaia Black Hole Orbits page.
Hunch seed: the 12 fail one specific test. Test: list which test each of the 12 fails. Held up if: most fail the same one.

## A known brown dwarf our own test nearly threw out (HD 68638 A b)
On day one our neighbours test ruled out a known brown dwarf because it counted faint sources that are not real stars in
Gaia's catalogue. We stopped the run, wrote down the fix, and it passed. A good "I made a mistake and caught it" story.
Source: Gaia DR4 search notes, 3 Dec 2026 (ops/gaia-dr4/PROCESS_NOTES.md).

## Leads still waiting for vetting
TIC 165428213 (TTS-0165), five edge-on eclipsing-pair leads (TTS-0169), and an unvetted 17.5% dip on TIC 287846583
(TTS-0166). Name them as leads, with the tests still to come.
