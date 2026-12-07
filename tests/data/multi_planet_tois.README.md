# multi_planet_tois.csv: confirmed planets on stars with several confirmed planets

The list behind the scorecard lines `deep_multi_found`, `deep_multi_pass` and `deep_multi_weaker_pass`
(`tools/scorecard.py`), added 7 Dec 2026 before DIPLO's Peel (test each weaker signal with the stronger ones taken
out) is graded. Frozen: add rows with a new baseline, never remove one.

How it was drawn, by rule, before any of these stars was run with Peel's final code:

1. NASA's TOI list as fetched for fresh blind set D (7 Dec 2026): every TOI the follow-up team lists as a confirmed
   (CP) or known (KP) planet, on stars with two or more of them.
2. Only stars the project had already used (set D's list of 187,796 used stars), so no fresh star is spent.
3. Left out: every star in blind sets A, B, C and D (`searches/TTS-0195`, `0199`, `0209`, `0228`) and in the fresh
   scorecard sample (`searches/TTS-0069`). That leaves 60 stars and 140 planets: Peel's development set.
4. The 60 stars in order of the SHA-256 hash of their TIC number; TOI-270 (the star that prompted Peel) left out;
   TOIs with no listed period left out, and a star left out if that leaves it fewer than two; then the first 30 stars that DIPLO could read on 7 Dec 2026 (every one tried could).

Columns: `toi`, `tic`, `period` (days, NASA's), `disposition` (CP or KP), `depth_ppm` (NASA's), `weaker` (1 unless
it is the deepest listed dip on its star: the planets that are searched for and tested next to a stronger signal).
A planet counts as found when a search signal is within 0.3% of its period, and as passing when such a signal passes
every quality gate ("already known" gates ignored), as for the other known-planet lines.
