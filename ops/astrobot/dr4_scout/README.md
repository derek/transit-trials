# Gaia DR4 scout, 5 Dec 2026 (feeds ops/astrobot/TOPICS.md and the ledger's Hunch leads H-184001 to H-184013)

Result: Gaia's list of planet-like dippers (`vari_planetary_transit`, 1,007 stars) has 468 stars on no NASA, TOI or
CTOI list. They are leads to check in TESS, not planets. The same scout turned up 6,222 "compact companion" stars and
150 "jerk" planet candidates. Everything here is an unvetted signal.

Source: ESA Gaia archive TAP (gea.esac.esa.int/tap-server), answered on 5 Dec 2026 about 09:40Z, so no mirror was needed;
Heidelberg and the bulk files were not used. Lists matched: ExoFOP TOI and CTOI (shared-data/lists, 4 Dec copies) and the
NASA Exoplanet Archive `pscomppars` table (fetched 5 Dec). Position match within 20 arcsec; the nearest listed star is
thousands of arcsec away for the unlisted ones, so the split is clean (539 listed, 468 not).

## Files
- `gaia_troi_not_on_nasa_toi_lists.csv`: the 468 stars, with Gaia's candidate name (`Gaia-TROI-NNNNN`), review comment,
  period, depth (Gaia's own units), duration, number of dips, and the duration-check ratio below.
- `transit_shortlists.csv`: `bright14` (14 brightest clean), `ultrashort6` (periods under 0.8 d), `long5` (over 20 d).
- `compact_companion_bright7.csv`: from `vari_compact_companion` (6,222 stars), G under 13, RUWE under 1.4, 3-sigma
  mass-ratio lower bound above 0.6.

## "Clean" filter (a crude screen, written once, not tuned)
Not marked REJECTED by Gaia; not in `vari_eclipsing_binary`; 10 or more dips; RUWE under 1.4; Gaia's duration between
0.3 and 1.3 times the central duration of a Sun-density star, 13 h x (P/365.25 d)^(1/3). That duration check does not
separate listed (39% outside) from unlisted (45% outside): ranges overlap, so it is only a rough screen. 158 of the 468
pass. Not checked: whether TESS observed each star (first job of every queue line; no coverage means unmeasured).

## Caveats
Gaia's depth units and its period reliability are not verified here (in DR3 only 7% of known hot Jupiters had Gaia's true
period ranked first). Lists of known planets change daily. Nothing here was vetted.
