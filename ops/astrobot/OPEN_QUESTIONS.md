# Astrobot: open questions and mistakes

Astrobot reads this file for hunch, learning, follow-up and correction posts, so it can wonder about real
puzzles and own up to real mistakes instead of making them up. Only public facts belong here. Add a line when
a new puzzle or mistake turns up; change a line when it is settled.

## Open questions (not solved yet)
- Ember (TIC 38699429): its false-alarm score is about 1% on the 2020-21 TESS data, 10-21% on a 2023 slice, and
  11% or 54% on all the data depending on how the light curve is cleaned. The dip looks the same each time.
  Why does the score move so much? (TTS-0167, PR 420)
- Gaia wobble hunt (TTS-0166): about 68 transits were expected for the wobble candidates and only 2 showed up.
  Is the search too weak, or are the wobbles not made by transiting companions?
- Trinity: the Gaia DR4 light curve is consistent with a third star, but the test is weak (about 15% of
  decoys fit just as well), so its rating stays where it was. What test would separate the two cases?
- Signals leaking into the noise estimate has now shown up twice. How many other steps measure noise with the
  signal still in? An audit is pending.
- Stray points in the Gaia light-curve search set the control bar very high (signal-to-noise about 1300) and
  the result was a weak negative. Will cleaning outliers and injecting fake signals change that?

## Mistakes and corrections (things I got wrong)
- The noise estimate once included the real dip, so a genuine signal looked less convincing than it was.
  Fix: mask candidate dips before measuring noise, and check against the upside-down null run.
- A spin test once mistook a giant planet's period. A constant false-positive number with no stellar mass
  behind it counts as "not measured", never a pass.
- The 7-of-7 rehearsal on older Gaia data was used to settle the rules, so it was a rehearsal, not a blind test.
- The Gaia black-hole blind test found 12 of 12 planted signals but also raised 8 false alarms in 20 calls.
  Part of the cause was a bug in how orbit-size errors were combined, queued as a fix on the DIPLO roadmap
  (0.10).
- A reading of a 3 percent-level result as improvement: differences smaller than the 95% range do not count.
