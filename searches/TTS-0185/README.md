# TTS-0185: Hunch test H-0169: does a tilt close to edge-on make Gaia's short orbits better eclipse finders?

**Result: Not settled (inconclusive).** Among 157 measured stars whose Gaia DR4 orbit is tilted 4-10 degrees away from
edge-on (not 0-2 degrees), 11 (7.0%, 95% range 4.0-12.1%) dip in TESS at exactly Gaia's orbit period. The same search on
edge-on orbits of the same brightness gave 27 of 139 (19%, 13.7-26.8%; TTS-0169). So being close to edge-on does roughly
triple the hit rate, but tilted orbits still beat chance: about 1.8 stars would match by chance here (decoy periods
1.15%, 0.8-1.6%) and 11 did. Whether that counts as "held up" depends on which decoy rate is used (see Hunch follow-up).
No candidate; the 7 leads are leads for eclipsing pairs, not planets.

## The idea in plain words
Gaia DR4 lists stars that wobble on the sky because an unseen partner pulls on them. If the orbit is seen edge-on, the two
stars can pass in front of each other and the star dims every orbit. Earlier slices (TTS-0152, 0165, 0169 to 0176) only
looked at orbits within 2 degrees of edge-on and found many matches. The hunch (H-0169) was that this tilt is what makes the
orbit a good eclipse finder. This run checks the other side: orbits 4-10 degrees from edge-on, same brightness, same periods.

## Sample (`scripts/build.py`, `getG.py`, `eb.py`, `slice.py`; `data/sample.csv`)
- Gaia DR4 `nss_two_body_orbit`, all 1,788 bulk Parquet files read from ESA's CDN on 5 Dec 2026 (the same release as the
  edge-on slices; 34,929 astrometric orbits of 0.5-30 d and 1,381 within 2 degrees of edge-on, both counts identical to TTS-0152).
- Tilt from the orbit's Thiele-Innes constants (or Gaia's own inclination where given) within 4-10 degrees of 90.
  3,841 stars; Gaia G from DR4 `all_source_photometry`; kept G 10.65-11.53 (the brightness range of TTS-0169): 408 stars.
- Dropped 16 that Gaia lists as eclipsing (DR4 `vari_eclipsing_binary`, bulk files): 392. **160 drawn at random (seed 169)**,
  so the brightness spread matches the edge-on slice. Matched to the TESS Input Catalog by position (MAST); all 160 matched.
- Method, rule and decoys exactly as TTS-0169 (DIPLO 0.5.0, frozen `periodic_gates_v8`, nothing changed); 138 stars on NASA
  light curves, 19 on MIT QLP full-frame light curves, 3 with neither (unmeasured, no TESS light curve in either archive).

## What we found (`data/stars.csv`, `data/numbers.json`)
| Class | Stars |
| --- | --- |
| No dips at Gaia's period | 146 |
| Dips at Gaia's period, already in NASA's TOI/TCE lists (TIC 341419787, 243134452) | 2 |
| Dips at Gaia's period, a known variable at the star in VSX (TIC 241711735 IR Cet, 355367823 EO Gru) | 2 |
| Dips at Gaia's period, in none of the lists checked (leads) | 7 |
| No TESS light curve (unmeasured) | 3 |

Real: 11 of 157 (7.0%, 4.0-12.1%). Upside down: 1 of 157 (0.6%, 0.1-3.5%). Decoy periods matched in 36 of 3,140 windows
real (1.15%, 0.8-1.6%) and 6 of 3,140 upside down (`numbers.json`). The two VSX stars were counted as known by hand: the
catalogue periods (17.085 d and 11.223 d) are not within the 0.3% rule of the TESS period, but a catalogued variable
at the star is enough to say "downgrade". TESS Ten Thousand, SuperWASP (VizieR Harvard copy) and the TESS-SPOC full-frame
reports (MAST, fetched 2026-12-05 11:09 UTC) named none of the other 7. The 7 leads (TIC 24082628, 309600815, 315409405,
452518047, 164123159, 71189487, plus 98114591) are in none of the lists we checked, which never means new. Odd/even, pixel,
chance test at Gaia's period, literature look-up and TRICERATOPS were not run (unmeasured): this run measured a rate, not leads.

## Hunch follow-up
H-0169 (from TTS-0169): **inconclusive.** The lead said it held up if the match rate "falls to within twice the decoy rate
(about 4%) while the edge-on rate stays near 19%". The edge-on rate is 19% (TTS-0169). The tilted rate is 7.0% (4.0-12.1%): it is
under 8% (twice the written 4%), but this run's own decoy rate is 1.15%, and 7.0% is six times that, and 11 stars matched where
about 1.8 would by chance. The two readings disagree, and a 95% range of 4-12% overlaps both. **When in doubt it is not held up**,
so we call it inconclusive. What is clear: tilted orbits give 7.0% against 19% edge-on (ranges 4.0-12.1% and 13.7-26.8% do not
overlap), and the excess over chance is about 9 stars of 157 (5.7%) tilted against about 22 of 139 (16%) edge-on, roughly 2.7 times.

## Hunch
Hunch: none this run.

## Suggested test improvements
none. (This run measured a rate; no gate, fake planet or known planet was involved.)

## Sources and files
Gaia DR4 bulk Parquet (cdn.gea.esac.esa.int, 5 Dec 2026, no outage); TIC via MAST; TESS light curves via the shared cache
(NASA SPOC, MIT QLP); VizieR Harvard copy for TESS Ten Thousand and SuperWASP; TESS-SPOC full-frame reports at MAST. One
catalogue step stalled once on a slow archive and ran fine on a second try (same sources). Scripts in `scripts/`; data in
`data/` (`search.jsonl.gz` is the search output, real and upside down). Model: claude-sonnet-5-5. Intro and README written by hand.
