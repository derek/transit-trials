# Process notes: hot-subdwarf eclipse and transit search (2026-11-27)

Every step and every process change, for the transit-trial guide. Model for all steps: claude-opus-5-5.

## Sample
1. **Catalogue:** Culpan et al. 2022 known (spectroscopically classified) hot subdwarfs, VizieR
   `J/A+A/662/A40/knownhsd`, from the Harvard mirror (`vizier.cfa.harvard.edu`). The bigger `hotsd` table
   (61,585 Gaia candidates) is left for a later full-frame-image run.
2. **2-min data:** TESS 2-min target lists S1-S100 (`tess.mit.edu/public/target_lists/2m/`), matched at 3" with
   both the J2000 and the Gaia-epoch position (white-dwarf lesson), TIC Tmag within 1 mag of Gaia G.
   3,476 matches; slice 1 = G < 14.5 (1,140 stars). Overlap with earlier runs in the verdicts table: 6 stars in
   the circumbinary hunt, 2 in the white-dwarf run; no earlier verdict on this test.

## Search (scripts/s03_search.py, ffa_sd.py; adapted from the white-dwarf run)
3. Same prep as the white-dwarf run: PDCSAP, QUALITY == 0, 6-h running median, upward-only 4-sigma clip,
   +-8-sigma cap, FFA per sector, S/N^2 summed over sectors, SDE against a running median/MAD in log period.
4. **Changed for a 0.2 Rsun star:** periods 0.05-5 d (HW Vir systems sit at 0.07-0.3 d); FFA duty cycle up to
   25% (a red-dwarf eclipse at 0.05 d covers ~28% of the orbit; the white-dwarf value of 5% would miss it);
   shortest box 0.3 x the central-transit length of a small body, max(2, 8.4 P^(1/3)) min; longest box
   84 P^(1/3) min (red-dwarf companion) and at most 25% of the period; single-dip boxes 4-128 min.
5. Known answer: HW Vir (TIC 156618553, G 10.6, one sector) was found at 0.05836 d = half its 0.11672-d period,
   SDE 6,443, true period second; it then stops at S2 (one sector = unmeasured), as do two other published
   HW Vir systems (TIC 435235224, TIC 225709484). Upside-down one-sector peaks passing S1 + S0r reach only SDE 13,
   so a one-sector star with SDE in the thousands is real; checking those by hand against VSX is cheap and should
   be part of the run (`onesector_strong.csv`). A hot subdwarf + red dwarf with reflection light folds best at
   half the period; the n/m period match handles it.
6. Speed: 1,140 stars x (real + upside-down) in 4.6 min on 3 processes from a warm cache; download through
   lccache 12 min (1,140 stars, 5,051 sectors, 0 errors).

## Gates and null (scripts/sdgates.py, s07_gates_apply.py; calibration/sdb_gates_v1.yaml)
7. Same gates as the white-dwarf run except the box length: S1 width, S0r dip/bump > 3, S2 >= 2 sectors and
   no sector > 60%, applied identically to real and upside-down peaks; S0 = upside-down maximum after them.
8. **Lesson: one large-amplitude variable can set the whole cutoff.** The null maximum (1354.10) is the flipped
   0.2666-d, ~25% wave of EC 21049-5649 (VSX DDE 98; SPOC TCEs at the same period). A 6-h running median can't
   follow a 6.4-h wave that big, so the flipped wave left dip-like residues at 1/4 of its period that passed the
   dip/bump gate (ratio 3.11). The next null value is 227.24. We kept the strict cutoff (no lowering after
   seeing the data) and report completeness at both values. Fix for a v2 (needs the never-get-worse check):
   flag stars whose light varies more than a few % on < 1 d and fit that wave out first, or detrend with a
   window tied to the trial period.
9. Single dips: real max SES 222 < upside-down max 728: none.

## Known-system check (scripts/s04_lit.py, s04_known.py)
10. For every star with a gate-passing peak above SDE 15 (real or upside-down): published variable/binary
    hot-subdwarf lists (Van Grootel+2021, Barlow+2022, Wang+2023, Sahoo+2020/2023, Baran+2023, Schaffenroth+2019,
    Kupfer+2015, Pelisoli+2020; 5"), VSX (60"), TOI/CTOI lists, SPOC TCEs. All 6 stars above the cutoff and NY Vir
    are published systems. Schaffenroth et al. 2022 (TESS close sdB binaries, paper I) has no VizieR table;
    not needed since every system above the cutoff was already matched.

## Injections (scripts/s05_inject.py, s06_inject_eval.py)
11. 300 box transits (0.8-11 Re, P 0.06-4.5 d, b 0-0.8; M 0.47 Msun, R 0.20 Rsun) in real light curves of
    random sample stars, unchanged search and gates: 241 found (80%), 43 pass at the strict cutoff (14%),
    103 at 227.24 (34%). Losses: the cutoff (128), S2 one-sector/dominance (49), S0r (21). No fake under
    1.5 Re passes; P > 1 d fakes never pass at the strict cutoff.

## Recording
12. Verdicts: one row per star per orientation (`search.screened`, first failed gate or the passed gates +
    `search.sde`, best single dip `search.ses`), `novelty.known_object` + `verdict` fail for the 6 known systems.
