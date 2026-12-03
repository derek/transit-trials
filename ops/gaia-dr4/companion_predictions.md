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

## DR4 outcome (first look, 2 Dec 2026 ~16:00 UTC; data/pred_orb.csv)
Looked up by DR3 source_id in gaiadr4.nss_two_body_orbit. The id map (dr3_neighbourhood), RUWE and acceleration
tables could not be fetched (archive outage), so "no orbit" below is UNMEASURED until the ids are confirmed.
Update 2 Dec 20:25Z: the last 4 rows were measured from the DR4 bulk files (dr3_neighbourhood probable match, all_source_astrometry, all_source_rvs, nss_two_body_orbit, nss_acceleration_astro). All 4 DR3 ids map to the same DR4 id.

| Star | Prediction | DR4 | Outcome |
|---|---|---|---|
| HD 34001 | orbit ~623 d, wobble up to ~2.1 mas | Orbital 621.8 +- 1.2 d, a0 1.20 mas, e 0.27 | confirmed |
| TIC 300560295 | acceleration or long orbit (>~5 yr), wobble up to ~8.5 mas | Orbital 2,071 +- 53 d (5.7 yr), a0 6.9 mas; SB1 2,125 d | confirmed |
| EBLM J0629-67 | acceleration or orbit, period vs timing | Orbital 903.8 d, a0 0.98 mas; SB1 18.32 d (the pair) | consistent (no sharp prediction) |
| TIC 64143368 | no orbit with P < ~5 yr | no astrometric orbit; SB1 at 6.6195 d = our eclipse period 6.62005 d | confirmed; the SB1 independently shows the eclipsing pair is on this star |
| TIC 167304040 | acceleration | nss_acceleration_astro JerkColour, significance 11.0: acceleration RA -0.087 +- 0.008, Dec -0.028 +- 0.007 mas/yr^2; jerk RA -0.084 +- 0.016 mas/yr^3; RUWE 1.20 (DR4 id = DR3 id, probable match 0.24 mas) | **confirmed** (2 Dec 20:25Z, bulk files). The colour term means the photocentre shift depends on colour, which fits a light-emitting third star |
| TIC 53820968 | no orbit / acceleration | no orbit, no acceleration solution; RUWE 0.99, ipd 0; RV amplitude 153 km/s over 56 transits (the eclipsing pair itself) | **confirmed** |
| TIC 193980106 | planet: no orbit, flat RVs | no orbit, no acceleration; RUWE 1.03; 11 RV transits over 1,511 d: std 1.13 km/s vs mean error 1.09, chi2 p 0.86, RV UWE 0.74 | **confirmed** (planet-like). Constant RVs at the ~1 km/s level weakly disfavour a 50 MJ brown dwarf (K ~1.9 km/s) without excluding it |
| TIC 66692069 | SB1/SB2 orbit fitting the dip | no orbit solution of any kind; RUWE 2.16; RVs vary strongly (62.5 km/s range over 21 transits, chi2 p 0, RV UWE 28); RV scan-angle signal significance 5.6 (amplitude 26 km/s) | **missed** (no orbit to compare with the dip). It is clearly an RV-variable star, and the scan-angle signal hints that a neighbour contaminates the RV window |
