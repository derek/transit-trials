# Gaia DR4 wobble search: 25 giant-planet-range stars not on Gaia's own list (3 Dec 2026)

**Result: 25 stars show a wobble in Gaia DR4 that fits a companion of roughly 1 to 12 Jupiter masses and that is not on the Gaia team's published exoplanet-candidate list. All 25 are Weak candidates or lower. None is Vetted, and none is a planet.** One of them (the nearest, HD 121271 A) is most simply a known double star, so we rank it Unconfirmed signal. Not being on Gaia's list does not mean nobody has seen it: we also searched SIMBAD, ADS, the NASA Exoplanet Archive, exoplanet.eu and the TESS Objects of Interest list for each star and found no earlier report of a companion with this orbit. That search is partial (see "What we do not know").

The per-star list is [dr4_planet_range_leads.csv](dr4_planet_range_leads.csv) (same 25 rows, more columns).

## The idea in plain words
Gaia measures where each star sits on the sky about 70 times over 5.5 years. A star with an unseen partner traces a small ellipse, because both circle their shared centre. The size of the ellipse, the time for one lap and the star's distance give the partner's mass. Gaia's team published its own list of such stars. We asked which ones that list does not contain, and whether each survives our tests.

## The plan (written before DR4 came out)
The cuts were frozen on 30 Nov 2026, designed on Gaia DR3 where some answers are known, and hashed: [prereg_gp_v1.yaml](prereg_gp_v1.yaml) (companions under 13 Jupiter masses), [prereg_bd_v1.yaml](prereg_bd_v1.yaml) (13 to 80), [known_answers_v1.yaml](known_answers_v1.yaml) and [HASHES.txt](HASHES.txt). The gates W0 to W6 are explained in the [README](README.md). A missing measurement is "unmeasured", never a pass.

## The method on DR4 (3 Dec 2026)
1. **Orbits.** All DR4 orbit solutions where the companion's share of the pair's mass is below 0.02 (1,292,393 orbits), run through W0 to W5. The recovery test (known planets and brown dwarfs must be kept, known stars must not reach Weak candidate) passed.
2. **Planet range.** 1,215 stars reached Weak candidate in the giant-planet range. Of those, **33 are not on Gaia's published exoplanet-candidate list.**
3. **W6, our own refit** of the raw DR4 positions, from scratch, against 200 shuffled-date copies, with each year left out in turn, and with the period compared to Gaia's. 26 of the 33 pass W6 and 7 fail. When all of W0 to W6 are applied together, **25 of the 33 pass** (the project notes record 26 and 25 without naming the one star that drops out; I have not reconstructed which). The W6 results for all 33 are in `planet_range_33_w6v11.csv` in the project files.
4. **Extra checks on the 25:** TESS transit windows (a label, not a gate), a search of Gaia's own resolved-pair tables for a close companion star, SIMBAD, and an ADS full-text search by Gaia id.

### Changes made after seeing known stars (disclosed)
Two rules were changed on 3 Dec after the first DR4 run failed the recovery test, each because of a known star, each with a written addendum approved before the rerun:
- **W5 v1.1** ([addendum](dr4_run/prereg_wobble_v1_w5_addendum.md)): the neighbour check now counts only stars in the main Gaia catalogue, because DR4's tables also hold non-catalogue detections around bright stars. It had wrongly ruled out the known brown dwarf HD 68638 A b.
- **W6 v1.1** ([addendum](dr4_run/prereg_wobble_v1_w6_addendum.md)): our refit uses the same noise fix as the black-hole search, because Gaia's excess-noise number is inflated by the orbit itself in DR4.

A signal that only passes because of a rule decided after seeing it is a lead until new data confirms it, so please read the 25 that way.

## The 25 stars
Masses are in Jupiter masses; the bracket is Gaia's 2-sigma range, the next column is our own refit. Periods are in days (Gaia / our refit).

| Gaia DR4 source id | Distance (pc) | G mag | Mass, Gaia | Mass, our refit | Period | Tier | Notes |
|---|---|---|---|---|---|---|---|
| 6176833914259261568 | 16.8 | 8.9 | 3.7 (2.5-5.2) | 3.5 | 2001 / 1986 | Unconfirmed signal | resolved companion 2.25 arcsec; known visual binary (GJ 1181 A) |
| 5922125556008846208 | 19.5 | 12.8 | 2 (1.5-2.6) | 2 | 433 / 435 | Weak candidate |  |
| 5882042344287383936 | 25.2 | 10.2 | 1.1 (0.8-1.5) | 1.2 | 1702 / 2600 | Weak candidate |  |
| 3232591299792476672 | 26.2 | 10.6 | 6.2 (5.1-7.5) | 6.5 | 1755 / 1700 | Weak candidate | in a CARMENES M-dwarf catalogue; only 6 archival HARPS speeds in one week, too few to test (unmeasured) |
| 1581821822164588416 | 41.2 | 11.6 | 4.1 (3.2-5.1) | 4.3 | 439 / 440 | Weak candidate | resolved companion 2.78 arcsec |
| 5530262601162712064 | 46.7 | 6.6 | 2.9 (2.0-3.9) | 2.9 | 1320 / 1320 | Weak candidate | earlier Gaia DR2 motion study also shows an unseen companion (mass class unknown) |
| 4416473333850029568 | 48.8 | 10.9 | 9.5 (5.8-13.3) | 8.8 | 556 / 555 | Weak candidate |  |
| 2792368628103287552 | 52.9 | 11.1 | 1.8 (1.3-2.4) | 1.8 | 1424 / 1433 | Weak candidate |  |
| 3882616561177688576 | 57.5 | 10.5 | 10.1 (7.8-12.5) | 10.4 | 445 / 440 | Weak candidate | earlier Gaia DR2 motion study also shows an unseen companion (mass class unknown) |
| 6101113885650403968 | 61 | 11.9 | 11.5 (9.3-13.8) | 11.6 | 1614 / 1621 | Weak candidate |  |
| 4309443126807029888 | 71.2 | 12.6 | 7.2 (6.1-8.3) | 6.8 | 1202 / 1199 | Weak candidate |  |
| 5231062015236606208 | 83.8 | 9.2 | 12.6 (7.9-17.7) | 12.3 | 321 / 322 | Weak candidate | earlier Gaia DR2 motion study also shows an unseen companion (mass class unknown) |
| 1706063818604556160 | 90.7 | 11.3 | 5.8 (4.3-7.6) | 7.1 | 1848 / 1866 | Weak candidate |  |
| 2054447926173731840 | 108 | 11.8 | 5.6 (4.3-6.9) | 6.2 | 1402 / 1400 | Weak candidate |  |
| 6201508952353102464 | 110.8 | 13 | 10.6 (9.0-12.2) | 10.4 | 1063 / 1071 | Weak candidate |  |
| 1575477914949739392 | 113.4 | 12.8 | 7.5 (4.5-11.0) | 8.1 | 1710 / 1891 | Weak candidate |  |
| 3564392396877728256 | 119.9 | 12.1 | 3.5 (2.6-4.4) | 3.5 | 1518 / 1440 | Weak candidate |  |
| 2862419265528395520 | 120.4 | 13 | 11.8 (10.1-13.6) | 11.6 | 1322 / 1307 | Weak candidate |  |
| 2879160021551346560 | 130.9 | 11.9 | 4.8 (3.6-6.2) | 4.8 | 1325 / 1335 | Weak candidate |  |
| 3636299602636673024 | 131.9 | 11.6 | 5.9 (4.0-8.3) | 5.4 | 1659 / 1717 | Weak candidate |  |
| 6837602198819215488 | 140 | 12.4 | 9.8 (5.9-13.9) | 10 | 389 / 389 | Weak candidate | resolved companion 2.58 arcsec |
| 1844696738629149824 | 178.9 | 10.9 | 7 (5.3-8.8) | 9.8 | 990 / 975 | Weak candidate |  |
| 2972995260148572160 | 193.4 | 12.7 | 12.2 (10.6-13.9) | 12.1 | 1396 / 1414 | Weak candidate | component of a pair (HD 31956B) |
| 2052047726644785792 | 197.1 | 11.3 | 7.9 (5.1-11.5) | 9.1 | 1598 / 1476 | Weak candidate |  |
| 1244113628921113856 | 262.8 | 12.5 | 12.2 (8.1-17.1) | 11.6 | 1491 / 1599 | Weak candidate |  |

## What we do not know
- **The shuffle test is weak.** On 72 ordinary single stars with no Gaia orbit, 7 (9.7%, 95% range 4.8 to 18.7%) beat all 200 shuffled copies, and 28 more could not be measured. About 1 in 10 single stars passes that part of W6, so the agreement with Gaia's period does most of the work. See `W6_CONTROL.md` (project files).
- **Transits:** none of the 25 has a usable TESS window (the chance of a transit is 0 to 3% per conjunction). For 8 the window check is unmeasured because Gaia's orbit solution lacks a time of closest approach.
- **A hidden second star** is the main way to fake a small wobble. 3 of the 25 have a resolved companion star just outside our 2 arcsecond neighbour radius, flagged in the table. The red-excess check that would test for an unresolved pair failed its own calibration (4 of 8 known planet hosts failed it), so it is unmeasured for all 25, as planned. See [the method](dr4_run/prereg_wobble_v1_xp_check.md).
- **Are they already known? (checked 5 Dec 2026, all 25).** Nothing found in any of these, which is not proof they are new:
  - Not on Gaia's published exoplanet-candidate list, and none has a published orbit in Gaia DR3.
  - None is a host in the NASA Exoplanet Archive (6,476 hosts, matched by Gaia id and by position within 2 arcminutes), in exoplanet.eu (8,751 entries, same position test) or among the 8,175 TESS Objects of Interest (within 1 arcminute).
  - SIMBAD, by Gaia id: 20 of the 25 are listed, 5 are not in SIMBAD at all. None is listed as a planet host. The papers SIMBAD links are survey and catalogue papers (nearby-star catalogues, proper-motion lists, a HARPS archive, a CARMENES M-dwarf catalogue). Three stars (HD 72936, LP 490-23, HD 94189) appear in the Gaia DR2 proper-motion study of Kervella et al. 2019, which shows an unseen companion of unknown mass. HD 121271 A is a known double star in an astrometric mass-ratio study.
  - ADS full text, by Gaia id and by each SIMBAD name (name prefixes stripped): the only hit is G 82-48 in a CARMENES M-dwarf catalogue.
  - Not done: a search by position in radial-velocity and imaging catalogues (stars with high proper motion need care there), and a reading of the full text of every paper SIMBAD links. A radial-velocity or imaging paper could still mention one of these stars without a Gaia id.
- **G 82-48 (Gaia id 3232591299792476672):** six archival HARPS speeds exist, all from one week in 2007. They cannot tell a planet from a star (unmeasured). New speed measurements at one or two dates would decide it.
- **Where the files are.** The code is in this folder. The full outputs are in the project files (`discovery-gaia-dr4/wobble/dr4_run/`), not in the repo, because of size. The CSV here is the public copy of the 25 rows.
- Nothing here has been sent to anyone outside the project. Sharing a lead is the project lead's call.
