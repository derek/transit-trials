# Rule written before the speed data were analysed (7 Dec 2026, ~00:20 AM PT)

Only the row count (84 epochs, 83 valid) and column ranges had been looked at. No fit or periodogram yet.

Question (curiosity C-0012): is TIC 99146025's 3.0153-day dip made by a star, not a planet?

Gaia DR4 epoch radial velocities (Spectroscopy/RvsEpochParametersSingle, bulk files), valid rows only
(rv_validity_flag true, outlier_status 0).

"Two stars" holds only if all three hold:
1. Searched alone (circular orbit, periods 0.3-60 d, no TESS input), the strongest period is within 0.1% of
   3.01534 d (or of half / twice it), and fewer than 1 in 1,000 scrambled copies of the data (speeds shuffled
   among the same times) reach as strong a peak anywhere in the range.
2. Fitted at the TESS period and dip time, the swing K gives a companion mass whose lower 95% bound is above
   0.08 Sun masses (the smallest a star can be), using the TIC mass of the big star with a 20% error, an
   edge-on orbit (eclipses), and a jitter term fitted alongside.
3. The speed crosses its middle value within 0.1 of an orbit of the TESS mid-dip time (as a companion passing
   in front requires).

If 1 fails: "not measured" (Gaia's speeds can't tell). If 1 holds but 2 fails: the companion could be a brown
dwarf or planet; C-0012 stays open. If 3 fails: the speed signal is not tied to the eclipses; C-0012 stays open.
