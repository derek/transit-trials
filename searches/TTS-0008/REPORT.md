# Planets around white dwarfs in TESS: clean negative (2026-11-26)

**In plain words.** A white dwarf is the Earth-sized leftover core of a dead star. Because it is so small, a
planet passing in front of it blocks a big share of its light (an Earth-sized planet can block half), but only
for a few minutes. We searched the TESS 2-minute light curves of **6,041 white dwarfs** (all those brighter
than Gaia magnitude 17 that TESS watched at 2-minute or 20-second cadence) for repeating short dips with
periods from 4.3 hours to 4 days, and for one-off dips.

**Result: no new planet or debris candidate.** Nine stars cleared our noise threshold. All nine are explained:

| Star | What it is | How we know |
|---|---|---|
| TIC 267574918 (WD 1856+534) | the one known transiting planet around a white dwarf | found blind at the right period (1.40800 d) |
| TIC 124573902 | TOI 7388.01, already on NASA's list | TOI list; probably a small star or brown dwarf (infrared excess) |
| TIC 60040774 | known white dwarf + red dwarf eclipsing pair | published (Priyatikanto 2022; Cavalier 2026) |
| TIC 408253347 (SDSS J0110+1326) | known white dwarf + red dwarf eclipsing pair | VSX catalogue, period 0.332687 d |
| TIC 951282189 (EC 12250-3026) | known eclipsing white dwarf | VSX, period 0.1235 d (we found twice that) |
| TIC 389926045 | light from a pulsating RR Lyrae star 39" away | VSX period 0.325265 d = 3/2 of ours |
| TIC 1911836812 | light from a known eclipsing binary next to it | VSX period 0.5525 d = 2× ours |
| TIC 242743019 | light from an eclipsing binary 28" away (Gaia DR3 4194230182403940352) | TESS pixels: the light goes missing on that star |
| TIC 394131772 | light from an eclipsing binary 22" away (Gaia DR3 2141467159030730880) | TESS pixels, as above |

The last two neighbours are not in VSX or the Gaia eclipsing-binary table (5" search). They are ordinary
eclipsing binaries, not white-dwarf systems; we did not take them further.

**Why the "planet-like" ones are stars.** The length of the dip gives away the size of what passes in front.
Around a white dwarf a Jupiter-sized planet on an 8-hour orbit crosses in about 10 minutes. The known pairs
above have 20-minute eclipses, which needs something about a fifth of the Sun's size: a red dwarf.

**What we could have found.** We hid 600 fake planets in real light curves and ran the whole search on them
(figure `figures/injection_recovery.png`). The search found 94-100% of planets from 1.2 to 11 Earth radii; after
all the safety checks 53-68% survived; Mars-sized and smaller mostly not. The biggest loss is our rule that a
signal must show in two separate TESS sectors (16% of these stars have only one).

**How sure is "nothing new"?** The noise threshold comes from the same search run on every light curve turned
upside down: real dips never beat that by more than the nine above. A 2026 study (Cavalier et al.,
arXiv:2606.03850) searched the same TESS 2-minute data for ~37,000 white dwarfs and found ten new eclipsing
white dwarf + red dwarf pairs, nine of them fainter than our cut, which fits our finding nothing new among the
brighter ones. Robert et al. (2024) searched 313 polluted white dwarfs in TESS and also found no new transiting planets.

**Not done:** white dwarfs fainter than G = 17, 20-second data on their own, TESS full-frame images, and
periods beyond 4 days (single dips were searched there; none beat the noise).

Full search output (peaks, events, injections; 31 MB) is in the project folder `discovery-tess-planets/white-dwarfs/`; light curves come back with `scripts/s02_fetch.py` (lccache). Files here: `PROCESS_NOTES.md` (every step), `numbers.md` (every number and its source file), `scripts/`,
`results/` (search output), `figures/`, `known_systems.csv`. Verdicts table: sample `white-dwarfs-gf21-g17-2min`.
AI assistance: the search, vetting and this write-up were done by Claude (claude-opus-5-5).

Scripts run from a work folder (paths like `./wd_sample.csv`, `./dl/`, `./results/`, `./figs/`); order: s01 sample, s02 fetch, s03 search (`python3 s03_search.py A tics_A.txt`), s04 known systems, s05 injections, s06 vet, s07 gates, s08 pixels, s09 verdicts.
