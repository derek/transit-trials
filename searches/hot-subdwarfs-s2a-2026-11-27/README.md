# Eclipses and transits around hot subdwarf stars, fainter slice (G 14.5-15.5): clean negative (2026-11-27)

**In plain words.** A hot subdwarf is the bare, very hot core of a star that lost its outer layers, often to a
close companion. It is about a fifth the size of the Sun, so a red dwarf passing in front blocks 10-50% of its
light for 10-20 minutes, and a planet or brown dwarf would make a 1-25% dip. The first slice
(`searches/hot-subdwarfs-2026-11-27/`) searched the 1,140 brightest known hot subdwarfs. This hourly run takes
the next **991 known hot subdwarfs, Gaia G 14.5-15.5**, with TESS 2-minute light curves (4,581 sector light
curves, all downloaded, none missing), and runs the same search unchanged: repeating short dips with periods
from 1.3 hours to 5 days, and one-off dips.

**Result: nothing new.** Nine stars stood above the noise level after the cheap checks, and every one sits at a
whole-number fraction (1/1, 1/2, 1/3 or 1/4) of a period already catalogued for that star:

| Star | Our period (d) | What it is | Source |
|---|---|---|---|
| TIC 99641129 (HS 0705+6700 = V470 Cam) | 0.09565 | known HW Vir eclipsing pair (hot subdwarf + red dwarf) | VSX; Kupfer et al. 2015; Barlow et al. 2022; Wang et al. 2023 |
| TIC 455206965 (SDSS J082053.53+000843.4) | 0.09625 | known HW Vir pair with a brown-dwarf companion | VSX; Kupfer 2015; Schaffenroth et al. 2019 |
| TIC 264749962 (LAMOST J071857.66+073913.2) | 0.08446 | known HW Vir pair | VSX; Schaffenroth 2019; Wang 2023 |
| TIC 423311936 (A 46 = V477 Lyr) | 0.11793 = 1/4 of 0.4717 | known eclipsing nucleus of a planetary nebula | VSX; Barlow 2022 |
| TIC 91035708 (BPS CS 22943-177) | 0.23152 = 1/2 of 0.4631 | NASA's pipeline already flags 0.4631 d (SPOC TCEs) | SPOC TCE list |
| TIC 259864042 (EC 02406-6908) | 0.11519 = 1/4 of 0.4608 | catalogued variable | VSX; SPOC TCEs |
| TIC 356085716 (PG 1628+181) | 0.10310 = 1/3 of 0.3093 | ZTF HW Vir-type variable | Wang 2023; SPOC TCEs |
| TIC 179034615 (EC 04147-2518) | 0.16556 = 1/4 of 0.6622 | catalogued variable | VSX; SPOC TCEs |
| TIC 333419799 (HS 2333+3927 = V681 And) | 0.08591 = 1/2 of 0.1718 | known reflection-effect pair (no eclipse) | VSX; Kupfer 2015 |

Only the first three clear the strict noise level frozen in `calibration/sdb_gates_v1.yaml` (score 1,354);
all nine clear this slice's own upside-down noise level (score 215). Either way, nothing unknown is left.

**Noise level.** The same search on every light curve flipped upside down (where any "dip" is fake) reached a
score of 215 after the cheap checks, set by the flipped brightness waves of two known variables (PG 1203+574,
SPOC TCEs at 0.2078 d; KIC 12021724, VSX 0.6749 d): the same weakness the first slice found (a big smooth wave,
flipped, looks like dips). We kept the stricter frozen cutoff for any claim (we never lower a cutoff) and
checked everything above the lower own-null level by hand anyway.

**Sensitivity.** 200 fake planets were hidden in real light curves of these stars and the unchanged search run
again: 128 found (64%); 10 passed every check at the strict level (5%), 45 at this slice's own level (23%).
No fake smaller than 6 Earth radii passed at the strict level (3 Earth radii: 4 of 35 at the own level);
fakes under 1.5 Earth radii were almost never found (1 of 39 at 0.8 Re). Fainter stars, so lower than slice 1
(80% found, 14% passed).

**One-off dips: none.** Deepest real single dip scored 75, under the upside-down maximum of 314.
**One-sector stars** (the "two sectors" check can't be done, so they can't pass): strongest real signal
TIC 256844683 (GALEX J20399-1529, SDE 53 at 0.1318 d = 1/3 of its catalogued 0.3954 d; VSX EA/HW,
Schaffenroth 2019), well under the upside-down one-sector maximum (575).

**Not done (queued):** the last 1,315 known hot subdwarfs with 2-min data (G 15.5-17); hot-subdwarf candidates
in full-frame images; a fix for big smooth waves setting the noise level (needs the never-get-worse check).

Files: `numbers.md` (every number and its source file), `scripts/` (copied from the slice-1 folder; changes:
sample file `slice2a.csv`, `s04_known.py` reads `gated_B.csv`, `s09_verdicts.py` sample name and the known-star
list), `data/`. Run order: `s02_fetch.py slice2a.csv`, `SAMPLE=slice2a.csv s03_search.py B tics.txt`,
`s07_gates_apply.py B`, `s04_lit.py`, `s04_known.py`, `s05_inject.py 200 21`, `s06_inject_eval.py
results/inject_21.csv 1354.10` (and 215.05), `s09_verdicts.py`. Light curves come back with `s02_fetch.py`
(lccache). Cutoffs: `calibration/sdb_gates_v1.yaml` (added with the slice-1 search). TOI list fetched
2026-11-27T03:08Z, CTOI 2026-11-27T03:27Z (no TOI/CTOI on any of the nine stars). Verdicts table sample
`hot-subdwarfs-culpan22-known-g145-155-2min` (runs `..._50db82` real, `..._16adf8` upside-down).
AI assistance: search, vetting and write-up by Claude (model id in `provenance.json` and the verdicts table).
