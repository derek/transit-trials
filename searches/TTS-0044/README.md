# Eclipses and transits around hot subdwarf stars: clean negative (2026-11-27)

**In plain words.** A hot subdwarf is the bare, very hot core of a star that lost its outer layers, often
because a close companion pulled them off. It is about a fifth the size of the Sun, so anything that passes
in front of it blocks a large share of its light for a short time: a red dwarf companion makes 10-50% deep
eclipses lasting 10-20 minutes (the "HW Virginis" type), and a planet or brown dwarf would make a dip of 1-25%.
Big planet searches mostly skip these stars because they are rare, hot and faint. We searched the TESS
2-minute light curves of the **1,140 brightest known hot subdwarfs** (Gaia G < 14.5) for repeating short dips
with periods from 1.3 hours to 5 days, and for one-off dips.

**Result: nothing new.** Six stars passed every check and stood above the noise level, and all six are
eclipsing systems that were already published:

| Star | What it is | How we know |
|---|---|---|
| TIC 425064757 (AA Dor) | known eclipsing hot subdwarf + red dwarf | VSX, Kupfer et al. 2015 (P 0.2615 d) |
| TIC 193092806 (EC 10246-2707) | known HW Vir system | VSX, Kupfer 2015, Schaffenroth 2019, Wang 2023 (P 0.1185 d) |
| TIC 150713389 (HS 2231+2441) | known HW Vir system | VSX, Kupfer 2015, Wang 2023 (P 0.1106 d) |
| TIC 1564372072 (OGLE-BLG-ECL-000139) | known HW Vir system | VSX, Schaffenroth 2019 (P 0.0970 d) |
| TIC 148785530 (DD CrB) | known HW Vir system | VSX, Kupfer 2015, Barlow 2022 (P 0.1618 d) |
| TIC 396004353 (GALEX J14019-7513) | known variable | VSX (ASAS-SN, P 0.1315 d; we found half of it); NASA's own pipeline also lists it |

A seventh known system, NY Vir (PG 1336-018), cleared every check but fell below the noise level.

Three more very strong signals are on stars TESS watched for only one sector, so our rule "the dip must show in
two separate sectors" can't be checked and they can't pass: HW Vir itself (TIC 156618553, the namesake system,
found at half its 0.1167-d period), CSS J232652.4+123021 (P 0.2119 d) and 2MASS J18521800-2147506 (P 0.1611 d).
All three are published HW Vir systems (VSX; Schaffenroth et al. 2019; Wang et al. 2023). No upside-down
one-sector signal scored above 13, so this blind spot hides nothing else that is strong.

**Why the noise level is so high, and what that costs.** We set the noise level the usual way: run the same
search on every light curve flipped upside down, where any "dip" must be fake. Here the highest fake came from
one known variable star, EC 21049-5649, whose light swings by about 25% every 6.4 hours. Flipped, that swing fooled
the search, so the noise level sits at a score of 1,354. Without that one star the next-highest fake was 227.
We kept the strict value: we don't lower a cutoff after seeing the data. The cost: of 300 fake planets hidden in
real light curves, the search found 80%, but only 14% passed every check at that strict level (15-30% of the
3-11 Earth-radius fakes, none smaller). At the second-highest fake (227) it would have been 34%. Either way,
all 6 stars above the strict level, and NY Vir in between, are known systems.

**Below the noise level** (not candidates, noted for a future look): SDSS J061533.24+830110.5 (TIC 138440897)
shows a 0.3-0.5% dip every 0.2609 d that NASA's pipeline also flagged (a "TCE") but that is not in any list of
variable hot subdwarfs we checked; TYC 1337-283-1 and MWP 1 show nothing convincing by eye
(`figures/fold_*.png`).

**One-off dips:** none. The deepest real single dip scored 222, under the upside-down maximum of 728.

**Earlier work on the same stars.** Van Grootel et al. (2021) searched the first year of TESS data of 792 hot
subdwarfs for transiting planets and found none; Barlow et al. (2022), Sahoo et al. (2020, 2023), Schaffenroth
et al. (2019) and Wang et al. (2023, ZTF) list the known eclipsing and reflection systems. This search adds up
to 100 sectors (5,051 sector light curves) and a box search tuned to the eclipse length a hot subdwarf allows.

**Not done (queued):** the remaining 2,306 known hot subdwarfs with 2-minute data (G 14.5-17), and the larger
Culpan et al. (2022) list of hot-subdwarf *candidates* in full-frame images; reflection-only systems (no
eclipse), which this dip search is not built for; a gate that ignores large smooth swings so one variable star
can't set the noise level.

Files: `PROCESS_NOTES.md` (every step), `numbers.md` (every number and its source file), `scripts/` (run in
order s01-s09 from a work folder holding `dl/`, `results/`, `figs/`), `data/` (sample, gated peaks, events,
injections, known-system matches), `figures/`. Light curves come back with `scripts/s02_fetch.py` (lccache).
Verdicts table: sample `hot-subdwarfs-culpan22-known-g145-2min` (runs `..._9be6b0` real, `..._52187b` upside-down).
Cutoffs: `calibration/sdb_gates_v1.yaml`. AI assistance: search, vetting and write-up by Claude (claude-opus-5-5).
