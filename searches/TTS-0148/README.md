# TTS-0148: Did Gaia DR4 list any of our cases? (Gaia focus B1, 2 Dec 2026)

**Result: none of our 41 cases was listed by Gaia before we found it, and 23 of them now appear in Gaia DR4's own
lists, released today, mostly at our period.** Gaia's new orbit table matches the third-star orbits we worked out from
eclipse timing for Metronome, Glare, Huddle, Anchor and Jitter (within the errors), and roughly for Chorus, Waltz,
Beacon, Carousel and Quartet. Those orbits were written down as forecasts before DR4 came out, so this is an
independent check of them, not a novelty problem. 18 cases, Ember and Outpost among them, are in none of the three
lists; that only means Gaia did not list them, not that nothing is there.

## What this search does
Gaia DR4 came out on 2 Dec 2026 with three lists made by the Gaia team itself:
- `vari_planetary_transit`: about 1,000 stars that Gaia saw dim in a planet-like way;
- `vari_eclipsing_binary`: about 2.4 million eclipsing pairs of stars;
- `nss_two_body_orbit`: about 5.9 million stars with a fitted orbit around an unseen or blended partner (from the
  star's wobble on the sky, its changing speed, or both).

We looked up every case in `cases/` (41, TTC-0001 to TTC-0041) in those three lists by its Gaia DR4 number and
compared Gaia's period with ours. A listing at our period (within 0.3%) or at a simple ratio n/m of it (n, m up to
10) is the same signal. For third-star orbits, which are long and less precise, we also call it a match when the two
periods are within 5% or within twice Gaia's error.

## How the stars were matched
TIC -> Gaia DR3 with `lc.gaia_for_tic` (the TIC holds DR2 numbers). DR3 -> DR4 with Gaia's own
`gaiadr4.dr3_neighbourhood` table, probable matches only: 39 stars, one match each. Coinflip, Sidecar and Mimic have
new numbers in DR4. Mask and Outpost have no probable-match row; a 5" cone search of `gaiadr4.gaia_source` at the DR4
epoch finds each under the same number, 0.002" and 0.0002" from the predicted place, with the same brightness. All
41 are therefore measured; none unmeasured. The look-ups also included the DR3 numbers, so a renumbered star could not
hide a listing; no DR3-only number came back. File: `data/dr4_ids.csv`.

Lists fetched from the ARI Heidelberg Gaia mirror on 2 Dec 2026: `dr3_neighbourhood` 13:54Z, `vari_planetary_transit`
13:55Z, `vari_eclipsing_binary` 13:55Z, `nss_two_body_orbit` 13:56Z (`data/meta.json`, `data/queries.log`).

## Results (every listing, from `data/summary.csv`)

**Transit list (1 case).** Goliath (TTC-0023, TIC 93622019) at 2.12386 days, our period. Gaia DR3 had it at 2.8317
days, a wrong period; DR4 now has the right one. Already noted in Goliath's DR4 report (PR #363).

**Eclipsing-binary list (8 cases).**

| Case | Ours (days) | Gaia DR4 (days) | Relation |
|---|---|---|---|
| Graze TTC-0001 | 4.992027 | 4.99204 | same |
| Beacon TTC-0028 | 2.5055 | 2.50557 | same |
| Huddle TTC-0034 | 1.3884 | 1.38841 | same |
| Pendulum TTC-0030 | 1.1231 | 1.12308 | same |
| Tandem TTC-0029 | 2.0980 | 2.09798 | same |
| Glare TTC-0033 | 3.3638 | 5.04531 | 3/2 x ours (Gaia picked a wrong multiple) |
| Metronome TTC-0002 | 3.959 | 0.32316 | different (no simple ratio) |
| Trinity TTC-0005 | 5.819 | 0.22696 | different (no simple ratio) |

Graze matters most here: its page said it was in no eclipsing-binary catalogue. That stays true for the time we found
it (24 Nov); Gaia DR4 now lists it independently, and the case page says so. For Metronome and Trinity, Gaia's
eclipsing-binary period is far from the eclipses TESS sees. Gaia sees each star only about 70 times in 5.5 years, so a
wrong period is common in that table; we did not look further.

**Orbit list (20 cases, 31 solutions).** Third-star orbits, ours from eclipse timing (written before DR4) vs Gaia's:

| Case | Our outer orbit | Gaia DR4 orbit | Agreement |
|---|---|---|---|
| Metronome TTC-0002 | 622.8 ± 0.2 d, e 0.28 | 621.8 ± 1.2 d, e 0.27 | within 1 sigma |
| Glare TTC-0033 | 1,348 d (1,344-1,356), e 0.52 ± 0.01 | 1,347.7 ± 2.4 d, e 0.505 | period same; shape close |
| Huddle TTC-0034 | 322 ± 1 d, e 0.33 ± 0.03 | 322.7 ± 0.3 d, e 0.28 | period same; shape within 2 sigma |
| Anchor TTC-0027 | 1,040 ± 6 d | 1,047.0 ± 3.2 d | about 1 sigma |
| Jitter TTC-0004 | 907 d, e 0.52 | 903.8 ± 2.5 d, e 0.525 | 0.4% apart |
| Chorus TTC-0032 | 764 d (759-771), e 0.18 ± 0.12 | 774.5 ± 4.8 d, e 0.14 | 1.4% apart, just outside our range |
| Waltz TTC-0026 | 1,338 d (1,329-1,347), e 0.27-0.32 | 1,371 ± 33 d, e 0.50 | period within Gaia's error; shape differs |
| Beacon TTC-0028 | about 3,170 d (2,950-3,460), e 0.69-0.75 | 3,617 ± 535 d, e 0.74 | within Gaia's (large) error; longer than DR4's 5.5 years |
| Carousel TTC-0006 | 2,127 ± 7 d, nearly round | 2,071 ± 53 d (wobble), 2,125 ± 207 d (speeds), e 0.07-0.10 | about 1 sigma |
| Quartet TTC-0035 | 432 d | 430.1 ± 3.0 d | 0.4% apart |

Settling each case's dated "What we expect to see" lines against these orbits is Gaia focus B5 and DR4 Search 3
(other threads); this search only records the listings. Carousel's were checked in PR #363.

Orbits that Gaia DR3 already had and our cases already quote, now refined by DR4: Tandem 288.9 d (DR3 287.6),
Pendulum 262.7 d (DR3 260.8), Cinder 614.5 d (DR3 612), Mask 12.128 d, Swing 26.652 d.

Orbits at the eclipse or dip period itself (Gaia sees the star's speed change on that orbit): Stowaway 6.6195 d,
Jitter 18.320 d, Huddle 1.3884 d, Quartet 6.8175 d (half of pair A's 13.62 d), and Outsize 13.5686 d. Outsize was
ruled out as a planet candidate on 1 Dec; Gaia's speeds now show a star-sized partner (speed swing ±13.5 km/s) on the
same 13.57-day orbit, which agrees with that (noted on its page).

Other orbits: Tremor (TTC-0041, a planet candidate, TOI-4505.01) gets a 636.4 ± 1.7-day orbit, eccentricity 0.27,
significance 51. That is the hidden companion Gaia DR3 hinted at with an acceleration, not the 19.5-day object; what
it is was not worked out here (noted on its page). Sidecar's 391.6-day orbit has significance 0.6, too weak to mean
anything, and Stray's 3,071 ± 711-day orbit is flagged by Gaia as poorly constrained.

**In none of the three lists (18 cases):** Ember, Duet, Marathon, Scorch, Solo, Pebble, Shadow, Blaze, Decoy,
Coinflip, Sway, Dusk, Outpost, Sprint, Whisper, Mimic, Limbo, Stutter.

## Is anything less new than we said?
No. Gaia DR4 became public on 2 Dec 2026, after every one of these finds, so no listing came first. The listings are
independent second sightings. Graze's and Goliath's pages now quote them; Outsize's and Tremor's pages quote Gaia's new
orbits. One verdicts row per listing (or per case with none) was written under the new info-only test
`novelty.gaia_dr4_lists` (sample `gaia-dr4-novelty-cases`).

## Reproduce
```
python3 scripts/lookup.py <repo> <out>     # TIC -> DR3 -> DR4 numbers, then the three DR4 lists (ARI, ESA fallback)
python3 scripts/analyse.py <out> [--record]  # period comparison -> summary.csv (and verdict rows)
```
`scripts/periods.py` holds our periods, copied from each case.yaml's facts. The Gaia mirrors were slow on release day
(ESA's archive refused with "too many jobs in the queue"); every query here went through ARI.

## Suggested test improvements
none. (Process note added to docs/PROCESS_GUIDE.md lesson 11: `dr3_neighbourhood` can lack a probable-match row for a
star that keeps its number in DR4; the position fallback finds it.)
