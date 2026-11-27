# Eclipses and transits around hot subdwarf stars, faintest slice (G 15.5 and fainter): clean negative (2026-11-27)

**In plain words.** A hot subdwarf is the bare, very hot core of a star that lost its outer layers, often to a
close companion. It is about a fifth the size of the Sun, so a red dwarf passing in front blocks 10-50% of its
light for 10-20 minutes, and a planet or brown dwarf would make a 1-25% dip. Slice 1
(`searches/hot-subdwarfs-2026-11-27/`, G < 14.5) and slice 2a (`searches/hot-subdwarfs-s2a-2026-11-27/`,
G 14.5-15.5) searched the brighter known hot subdwarfs. This hourly run takes **the last 1,315 known hot
subdwarfs with TESS 2-minute light curves, Gaia G 15.5-20.0** (1,223 of them brighter than G 17; median 16.1),
5,438 sector light curves, all downloaded, none missing. Same search, unchanged: repeating short dips with periods
from 1.3 hours to 5 days, and one-off dips. This finishes the 2-minute part of the known-hot-subdwarf list.

**Result: nothing new.** Five stars stood above this slice's own noise level after the cheap checks, and every one
sits at a whole-number fraction (1/1, 1/2 or 1/4) of a period already catalogued for that star:

| Star | Our period (d) | What it is | Source |
|---|---|---|---|
| TIC 467187065 (SBG2019 J296.1785+54.8285) | 0.064162 | known HW Vir eclipsing pair (hot subdwarf + red dwarf or brown dwarf) | VSX; Schaffenroth et al. 2019; Barlow et al. 2022; Wang et al. 2023 |
| TIC 1023690348 (OGLE-GD-ECL-11388) | 0.073906 = 1/2 of 0.147806 | known HW Vir pair | VSX; Schaffenroth 2019 |
| TIC 342025025 (Abell 63 = UU Sge) | 0.116262 = 1/4 of 0.465069 | known eclipsing nucleus of a planetary nebula | VSX; Barlow 2022 |
| TIC 1957912171 (LAMOST J210401.41+343636.2) | 0.059275 = 1/2 of 0.118552 | known HW Vir pair | VSX; Schaffenroth 2019; Barlow 2022; Wang 2023 |
| TIC 742806233 (LAMOST J073935.74+564233.2) | 0.341789 | catalogued variable (VSX 0.341735 d); NASA's pipeline already flags 0.3417 d (SPOC TCEs) | VSX; SPOC TCE list |

Only the first two clear the strict noise level frozen in `calibration/sdb_gates_v1.yaml` (score 1,354); all five
clear this slice's own upside-down noise level (score 269). Either way, nothing unknown is left.

**Noise level.** The same search on every light curve flipped upside down (where any "dip" is fake) reached a
score of 269 after the cheap checks, set by the flipped brightness wave of a catalogued variable (FBS 0021+418,
TIC 440171028, at 1/4 of its 0.3867-d VSX/TCE period; next EC 06272-8638 at 201, a 0.4757-d variable). That is the
same big-smooth-wave weakness slices 1 and 2a found. We kept the stricter frozen cutoff for any claim (we never
lower a cutoff) and checked everything above the lower own-null level by hand anyway.

**Known planet candidate check.** One NASA TESS candidate is in this slice: TOI-464.01 on TIC 398733009 (0.8186 d,
4.5% deep; the follow-up team already lists it as a false positive). We found it at 0.8186 d (score 98), below this
slice's noise level, so it was not flagged.

**Sensitivity.** 200 fake planets were hidden in real light curves of these stars and the unchanged search run
again: 110 found (55%); 6 passed every check at the strict level (3%, all 11 Earth radii), 27 at this slice's own
level (14%; 6 and 11 Earth radii only). No fake of 3 Earth radii or smaller passed; fakes under 1.5 Earth radii
were never found. These are the faintest stars, so lower than slice 2a (64% found, 5% passed) and slice 1.

**One-off dips: none.** The deepest real single dip (score 177) and the deepest upside-down one (154) are both on
the same star, SDSS J232757.46+483755.2 (TIC 25476142), with "dips" deeper than 100%: bad data, not a dip. Both are
far under the frozen one-off cutoff (728).
**One-sector stars** (263 stars; the "two sectors" check can't be done, so they can't pass): the two strongest real
signals are known HW Vir pairs: TIC 442519020 (EC 20575-1423, score 1,070 at 0.07252 d = 1/2 of the VSX
0.14503 d; Schaffenroth 2019; Wang 2023) and TIC 471013743 (PG 1039-118, score 515 at 0.10751 d = VSX period;
Schaffenroth 2019; Sahoo 2023; Wang 2023). The upside-down one-sector maximum was 194.

**Not done (queued):** hot-subdwarf candidates in full-frame images; a fix for big smooth waves setting the noise
level (needs the never-get-worse check).

Files: `numbers.md` (every number and its source file), `scripts/` (copied from the slice-2a folder; changes:
sample file `slice2b.csv`, `s09_verdicts.py` sample name, own-null value and known-star list), `data/`. Run order:
`s02_fetch.py slice2b.csv`, `SAMPLE=slice2b.csv s03_search.py B tics.txt`, `s07_gates_apply.py B`, `s04_lit.py`,
`s04_known.py`, `s05_inject.py 200 22`, `s06_inject_eval.py results/inject_22.csv 1354.10` (and 269.12),
`s09_verdicts.py`. `s04_known.py` and `s09_verdicts.py` read `sdb_sample.csv` (the full Culpan+2022 2-min list,
`searches/hot-subdwarfs-2026-11-27/data/sdb_sample.csv.gz` from the slice-1 search). Light curves come back with
`s02_fetch.py` (lccache). Cutoffs: `calibration/sdb_gates_v1.yaml` (added with the slice-1 search). TOI list fetched
2026-11-27T03:08Z, CTOI 2026-11-27T03:27Z. Verdicts table sample `hot-subdwarfs-culpan22-known-g155plus-2min`
(runs `..._cb674d` real, `..._e13adb` upside-down). Four stars of this slice had already been searched in the
white-dwarf run (different star size, so a different test); they were searched again here.
Run note: the search list was built with `tac`, which glued the first and last ids together (no trailing newline);
those 2 stars were searched separately (tag B2) and merged before the gates.
AI assistance: search, vetting and write-up by Claude (model id in `provenance.json` and the verdicts table).
