# TTS-0286: Fragile pairs (wide pairs of fast stars, Gaia DR3 vs DR4)

**Result: our pair finder passes its known-answer test (it recovers 95.6% of the 9,735-pair key, which reproduces the paper's 9,637 to 1%), and Gaia DR4 gives 22,388 wide pairs of fast stars against 9,468 in DR3, with the shifted-sky control showing almost no false pairs below 100,000 AU. After hidden partners are removed, the four usable bins (1e3 to 1e5 AU) hold 18,845 pairs in DR4 and 8,300 in DR3. The widest bin (1e5 to 2.06e5 AU) is not usable: 21% of its DR3 pairs and 30% of its DR4 pairs are false. No dark-matter limit is computed here, and nothing here says dark matter was found.**

## What this is (plain words)
A dense clump of invisible matter passing close to a pair of stars that orbit each other very far apart (a "wide pair") would tug them apart. So counting how many such pairs exist, at each distance apart, is one way to look for clumps. This run only does the counting: it finds the widest pairs of fast-moving stars within 700 parsecs (about 2,300 light years) in Gaia's third and fourth data releases, checks the finder against a published answer, plants fake pairs to see how many it finds, and measures false pairs on a shifted copy of the sky. Standard diffuse dark matter is far too thin to leave a mark on these pairs; only dark objects or clumps far denser than expected could. A drop or a gap would be a lead for later work, not a result.

## Frozen rules
[PLAN.md](PLAN.md) was written and pushed before any DR4 pair was counted (hash in [HASHES.txt](HASHES.txt)); [PLAN_ADDENDUM_1.md](PLAN_ADDENDUM_1.md) corrected the key size and counting convention, also before DR4. Guards kept: the sealed seed of the parked gravity test was never opened, and a pair's speed difference was used only as a keep-or-drop cut, never tabulated against separation.

## 1. Known answer on Gaia DR3: passed
- Key: the El-Badry, Rix and Heintz 2021 catalogue rows that pass the published cuts (R <= 1, main sequence pair, both stars faster than 85 km/s, closer than 700 pc, at least 3 arcsec apart, proper-motion rule). With the Ramirez and Buckley 2023 rule that the proper-motion-difference error is at most 0.12 mas/yr, the key is **9,735 rows** (their paper: 9,637). Without that rule it would be 21,567; PLAN.md first said "about 23,000" because it left the rule out (addendum 1).
- Our finder, run on Gaia DR3 itself, recovered **9,305 of 9,735 (95.6%, 95% range 95.2% to 96.0%)**. Pass mark was 90%. Counting the 645 key rows that were not in our download as misses at the observed pass rate lowers it to about 92.6%.
- Misses by bin and reason: [data/known_answer.json](data/known_answer.json).

## 2. Fake pairs: finder is sound, but most fakes never qualify
20,000 fake companions were planted on real fast stars (separation 1e3 to 2.06e5 AU, orbital speed for 5 solar masses, errors like the parent).

| Release | Separation (AU) | Fakes | Pass every cut alone | Found in the full sky of real stars (of those) |
|---|---|---|---|---|
| DR3 | 1e3-3e3 | 3,343 | 33% | 99.8% (99.3% to 99.95%) |
| DR3 | 3e3-1e4 | 3,454 | 48% | 99.5% (99.0% to 99.8%) |
| DR3 | 1e4-3e4 | 3,279 | 45% | 99.7% (99.2% to 99.9%) |
| DR3 | 3e4-1e5 | 3,627 | 44% | 99.8% (99.4% to 99.9%) |
| DR3 | 1e5-2.06e5 | 2,234 | 42% | 100% (99.6% to 100%) |
| DR4 | 1e3-3e3 | 3,387 | 50% | 99.1% |
| DR4 | 3e3-1e4 | 3,581 | 73% | 99.2% |
| DR4 | 1e4-3e4 | 3,287 | 72% | 99.5% |
| DR4 | 3e4-1e5 | 3,684 | 70% | 99.8% |
| DR4 | 1e5-2.06e5 | 2,243 | 66% | 99.9% |

**The frozen pass mark (at least 80% of fakes recovered in every bin) is NOT met as written**: only 33% to 73% of fakes are recovered. The cause is the rule that a pair's proper-motion-difference error must be at most 0.12 mas/yr (the published rule we are reproducing): fakes on stars with noisy motions fail it, exactly as real pairs do. The finder itself loses under 1% of the fakes that qualify. We split the loss this way after seeing the first result; the split is not in the plan. Consequence: every count below is a count of pairs that pass this error rule, and **DR4's smaller errors let more pairs pass (about 50% to 73% of fakes, against 33% to 48% in DR3). That alone raises the DR4 count.**

## 3. The table
Pairs found, false pairs (mean per shifted sky, four offsets of 1 degree, divided by 2 because a chance pair shows up twice), and pairs left after dropping any star with RUWE above 1.4, a Gaia non-single-star solution, or radial-velocity scatter (rv_renormalised_gof above 4). 95% ranges are exact Poisson. A bin counts only if false pairs are under 20% of pairs.

| Release | Separation (AU) | Pairs (95% range) | False pairs (95% range) | Usable? | Pairs after hidden-partner drop |
|---|---|---|---|---|---|
| DR3 | 1e3-3e3 | 4,182 (4,056-4,311) | 0.0 (0-0.5) | yes | 3,629 |
| DR3 | 3e3-1e4 | 3,658 (3,540-3,779) | 0.25 (0.03-0.9) | yes | 3,213 |
| DR3 | 1e4-3e4 | 1,267 (1,198-1,339) | 0.0 (0-0.5) | yes | 1,150 |
| DR3 | 3e4-1e5 | 338 (303-376) | 2.1 (1.2-3.4) | yes | 308 |
| DR3 | 1e5-2.06e5 | 23 (15-35) | 4.9 (3.5-6.7) | **no (21% false)** | 21 |
| DR4 | 1e3-3e3 | 9,398 (9,209-9,590) | 0.0 (0-0.5) | yes | 7,908 |
| DR4 | 3e3-1e4 | 8,885 (8,701-9,072) | 0.5 (0.1-1.3) | yes | 7,503 |
| DR4 | 1e4-3e4 | 3,156 (3,047-3,268) | 1.25 (0.6-2.3) | yes | 2,697 |
| DR4 | 3e4-1e5 | 875 (818-935) | 10.8 (8.6-13.3) | yes (1.2% false) | 737 |
| DR4 | 1e5-2.06e5 | 74 (58-93) | 21.9 (18.8-25.4) | **no (30% false)** | 59 |

Files: [data/final_table.csv](data/final_table.csv), pair lists [data/dr3_pairs.csv](data/dr3_pairs.csv) and [data/dr4_pairs.csv](data/dr4_pairs.csv).

## Things to know before trusting a count
- **The DR3-to-DR4 jump (2.4 times more pairs) is mostly not new pairs in the sky.** DR4 has smaller motion errors, so more pairs pass the 0.12 rule; DR4 also lists more stars. Keeping only DR4 pairs whose two stars also pass the DR3 star cuts still gives 7,702 / 7,027 / 2,499 / 703 / 46 pairs per bin (against 4,182 / 3,658 / 1,267 / 338 / 23 in DR3), so about 1.8 to 2 times more at the same stars. A fair test of "pairs missing at large separation" needs ratios between bins in one release, not DR3 against DR4.
- The shifted-sky control keeps star density and motions but not brightness or distance, so it may undercount false pairs among very faint stars.
- Hidden partners: DR4 flags more stars (3,647 of about 45,000 pair stars, 8%) than DR3 (1,189 of 18,936, 6%) mainly because DR4 lists far more non-single-star solutions (2,122 two-body orbits against 152). We used Gaia's own per-visit fits (RUWE, non-single-star tables, radial-velocity scatter). **Our own refit of Gaia's per-visit positions was not run at this scale (unmeasured).**
- The main-sequence cut is one fixed straight line in colour and absolute magnitude, not El-Badry's own classification; the known-answer test used El-Badry's classification for the key, so a few key pairs missed the line.
- Pairs are Gaia sources side by side with matching motion; some are triples with an unseen third star or clusters, and we did not hand-check any pair.
- Not done (outside this scope): any dark-matter limit, any separation-by-speed analysis, any fit to the separation distribution.

## What is here
- `scripts/finder.py` (pair finder), `s01_known_answer.py`, `s02_control_fakes.py` (DR3), `s03_release.py` (either release; the DR3 fake and control numbers in data/ came from the equivalent s02), `s04_hidden.py`, `s05_table.py`.
- Data sources: Gaia DR3 and DR4 from the ESA archive TAP (the work was split by sky pixel to stay inside its 60 second limit; two pixels of DR3 had to be split again because of its 50,000-row cap); El-Badry 2021 from the VizieR Harvard mirror.
- Write-up by Claude (Sonnet 5.5).

## Suggested test improvements
- Rerun the fakes with the 0.12 rule off, so the finder efficiency and the error-rule efficiency are reported separately in the plan.
- Compare separation bins inside one release (the shape of the distribution), not DR3 against DR4, and quote the ratio with its range.
- Refit Gaia's per-visit positions for the pairs that survive, as for the Swarm pairs (TTS-0258), before any pair is read as a gap.
- Add a control that matches brightness and distance, not only a shifted sky.

Hunch: none this run.
