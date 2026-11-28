# Hidden-companion checks: predictions written BEFORE Gaia DR4 (2026-11-26)

Written down before the data exist, so DR4 can prove them wrong. Wobble size = (orbit of the
eclipsing pair around the system's centre, from the eclipse-timing light-travel delay A:
a sin i = A x c) x parallax. This is the wobble of the pair; if the hidden third star is
itself bright, the measured wobble of the combined light is smaller (so these are upper-end
values; a smaller-but-nonzero wobble at the right period still supports the third body).

| Star | Eclipse-timing result (our ETV search) | DR3 today | Predicted wobble | What DR4 should show if we are right | What would refute it |
|---|---|---|---|---|---|
| HD 34001 (TIC 55369219) | light-travel orbit P2 = 623 d, A = 4.9 min | RUWE 4.26, acceleration solution, parallax 3.49 mas | 0.59 AU x 3.49 mas = ~2.1 mas | an astrometric ORBIT with period ~623 d (DR4 spans 2014-2020 = 3.3 cycles) | orbit at a clearly different period, or no orbit/acceleration and RUWE back near 1 |
| TIC 300560295 | ~6 yr cycle, +-18 min | RUWE 8.40, Acceleration9 | 2.2 AU x 3.91 mas = ~8.5 mas | acceleration or long-period orbit (P >~ 5 yr); large RUWE again | a short-period (< 1 yr) orbit that cannot make a 6-yr timing cycle |
| TIC 167304040 | ~9 yr cycle, +-18 min, plus apsidal motion | RUWE 1.12, flagged non-single (nss=2: acceleration) | 2.2 AU x 1.57 mas = ~3.4 mas | acceleration solution; curvature direction consistent over 2014-2020 | no acceleration with RUWE ~1 and small errors (would cap the wobble well below 3 mas) |
| EBLM J0629-67 (TIC 167208380) | eclipse-time jumps 50-110 min, depth change +30% | RUWE 3.17, nss=3 (acceleration + spectroscopic) | not predictable from a clean orbit | acceleration or orbit; period, if any, compared with timing jumps | none decisive; weakest test |
| TIC 53820968 (our new EB) | timing flat to ~0.5 min 2021-26 (no third body) | RUWE 0.92, single | < 0.06 AU x 2.02 mas = < 0.12 mas | no orbit/acceleration, RUWE stays ~1 | an orbit or acceleration with wobble >> 0.12 mas at a period our timing should have seen |
| TIC 64143368 (our new EB) | timing flat to ~0.5 min | RUWE 1.46, ipd_frac_multi_peak 34 (DR3 already sees a close double: likely the known neighbour TIC 64143376) | < 0.06 AU x 2.13 mas = < 0.13 mas | RUWE stays modestly high from the blend; no orbit | an orbit with a period < ~5 yr |
| TIC 193980106 (single-transit Saturn-size candidate, P ~120-170 d; Gaia DR3 2083119714778755840) | one 0.68% transit, 6 h | RUWE 0.93, single; only 3 RV epochs, spread 0.12 km/s; parallax 7.10 mas | planet (0.3 MJ): star wobble ~1.6e-4 AU x 7.1 = ~0.001 mas (invisible). Brown dwarf (50 MJ): ~0.026 AU x 7.1 = ~0.19 mas, RV semi-amplitude ~1.9 km/s | planet: no orbit, RUWE ~1, DR4 epoch RVs flat to ~1 km/s. Also: Gaia photometry epochs that show NO dip rule out some periods | an orbit or RV variation of ~2 km/s at P 120-170 d (= brown dwarf or star, not a planet) |
| TIC 66692069 (possible long-period EB; Gaia DR3 3012783974617222784) | one 3.25% dip, 2.0 h | RUWE 2.41; RV epochs scatter 60 km/s over 18 epochs (chi2 p = 0): already a spectroscopic binary in DR3 | stellar companion | an SB1/SB2 orbit (and maybe astrometric orbit) in DR4; the eclipse period should be the orbit period or a simple fraction of it | an RV orbit whose period cannot fit the dip (then the RV binary and the dip are different things, e.g. a blend) |

Notes on the two added stars: the TIC's GAIA column for TIC 193980106 is a DR2 id (2083119719080106496), which
returns nothing in DR3; the DR3 source was found by position (1.06" away, G 10.63). 3 RV epochs within 0.12 km/s
is a weak hint against a massive companion (random phases could miss the swing), not a result.

Numbers: parallaxes are DR3 (data/companion_targets_gaia_dr3.csv). Timing amplitudes from
discovery-third-bodies (report linked in project memory). TIC 38699429 is handled by the planet thread.
