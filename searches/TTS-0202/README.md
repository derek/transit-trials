# TTS-0202: Hunch test H-0173, does the eclipse sorting rule throw away real eclipsing pairs?

**Result: inconclusive, leaning no. Only 1 of the 16 stars that the rule dropped on its upside-down condition alone is a
published eclipsing pair (6%, 95% range 1-28%); the hunch needed at least 3. SIMBAD did not answer for any star, so the
count is not complete. No candidate; no rule was changed.** (6 Dec 2026, hourly run, analysis of saved files plus catalogue
look-ups.)

## What was tested
In the Gaia edge-on orbit hunts (line B24 of the ledger), each star's TESS light curve is searched for dips at the orbit
period Gaia measured. A sorting rule (not a DIPLO gate) then decides which matches deserve a closer look: the dip must beat
chance (p 0.05 or less), show at least 3 separate eclipses, and the **upside-down copy** of the light curve must not also
match Gaia's period (p above 0.10). The upside-down copy is our control: real noise looks the same either way up, so a
match there warns that the "dip" may be noise.

TTS-0173 had a hunch (H-0173): strong, regular eclipses keep failing only that upside-down condition, perhaps because a real
eclipsing pair's light curve also leaves a weaker flipped bump, so the rule may be throwing away real eclipsing pairs. Its
test, copied from the ledger: on slices 1-5 list the stars that fail only that condition, check each against VSX, TESS Ten
Thousand and the literature, and count how many upside-down signals a primary-depth-only match would also let through.
**Held up if** at least 3 of those stars are known eclipsing pairs AND the looser match lets through no more upside-down
signals than before.

## Plan (written before any script ran, `PLAN.txt`)
- Slices 1-5 = TTS-0165 (the leads of slice 1, TTS-0152), TTS-0169, TTS-0170, TTS-0172, TTS-0173; their saved chance-test
  files only (no light curve re-read).
- "Known eclipsing pair": listed as an eclipsing binary in VSX, the TESS Ten Thousand vetted list (Kostov+2025 table3), the
  SuperWASP false-positive list, the Gaia DR3 eclipsing-binary table, or named as one by a paper the literature look-up
  finds. A spectroscopic orbit alone does not count.
- "Primary-depth-only match": the upside-down condition counts against a star only when the flipped dip at Gaia's period is
  deeper than half the real dip (limit 0.5, the same "clearly weaker" limit as the 5 Dec fix in `tools/gaia_edgeon`).
- Cost: the old and new rules applied to every flipped copy (flipped copy as the signal, real copy as its control).

## What we found (`data/all_chance_rows.csv`, `data/stars_h0173.csv`, `numbers.json`)
| | Stars |
| --- | --- |
| Stars searched (all stars with a saved chance test in slices 1-5) | 76 |
| Pass the old rule | 29 |
| Fail only on the upside-down condition | 16 |
| ... of them a published eclipsing pair | 1 (TIC 43770392) |
| ... of them rescued by the primary-depth-only match | 10 (none of them a published pair) |
| Pass the primary-depth-only rule (and the 5 Dec score rule; same 39 stars) | 39 |
| Flipped copies that pass, old rule / new rule | 1 / 1 of 76 (TIC 88725141; 95% range 0.2-7.1%) |

- **The one published pair**, TIC 43770392 (TTS-0165), is in the IJspeert+2021 catalogue of eclipsing binaries among
  hot (OBA-type) stars, with an eclipse period of 26.95 d, the same as Gaia's 26.96 d. The looser rule would **not**
  rescue it: its flipped dip is 84% as deep as the real one.
- **The 10 stars the looser rule would let through are on no eclipsing-binary list we read.** 4 of them also have a Gaia
  DR3 spectroscopic orbit (I/357), and TIC 293435756 is a two-spectrum binary candidate in LAMOST and GALAH; that says they
  have a companion (every star in these slices was picked for having a Gaia orbit), not that anyone has listed them as
  eclipsing.
- The cost side held: the looser rule lets through no more flipped copies than the old one (1 of 76 either way).
- This also extends the replay in `tools/gaia_edgeon/README.md` (fix 2) to slices 1-3, which that replay could not reach:
  across slices 1-5 the 5 Dec score rule and the depth rule pick the same 39 stars (old rule 29), with the same 1 flipped pass.

## Hunch follow-up
- **Lead:** H-0173 (from TTS-0173).
- **Verdict: inconclusive.** Known eclipsing pairs among the 16: 1 (6%, 95% range 1-28%), below the 3 the hunch needed;
  flipped passes 1 of 76 under both rules (the cost condition held). It is inconclusive rather than "did not hold up"
  because SIMBAD (both copies) did not answer for any of the 16, and VizieR's all-catalogue search was cut off for 3 stars
  (2 look-ups end as unmeasured: TIC 286926100, 245872657), so a published pair could still be missing from the count.
  Every eclipsing-binary list named in the test did answer for all 16.
- Numbers: `numbers.json`, `data/stars_h0173.csv`; look-ups in `literature/<TIC>/`.

## Hunch (not a finding)
Being on no eclipsing-binary list may say little here: these are long-period pairs (Gaia periods 12-28 days), which TESS
sees eclipse only a few times, and such pairs are thin in the published lists. Only 1 of 16 dropped stars is listed
(`data/stars_h0173.csv`); if the 29 stars that pass the rule are listed about as rarely, the low count reflects the lists,
not the rule. That is a guess, and it is cheap to check with the same scripts on those 29 stars.

## Not checked (so none of this is a result)
SIMBAD (Harvard copy: no answer within 30 s, then HTTP 504 after 60 s; Strasbourg copy: HTTP 404 on its TAP address,
6 Dec 2026 06:40-07:00 UTC), so SIMBAD names and references are unmeasured for all 16. No light curves were re-read and
no eclipse shapes were fitted. Whether the rescued stars show a secondary eclipse was not measured here.

## Sources used
Saved chance tests of TTS-0165, 0169, 0170 (`data/chance_test.jsonl`) and TTS-0172, 0173 (`data/step3.jsonl`); positions
from each slice's `data/sample.csv` (Gaia, moved to J2000). TESS Ten Thousand (table3), SuperWASP, VSX (B/vsx) and Gaia DR3
eclipsing binaries (I/358/veb): **VizieR, Harvard copy** (`scripts/s02_lists.py`; known-answer check `s02b_known_answer.py`
found the SuperWASP pair TIC 407586428, the VSX row of TIC 247402658 and Algol). Literature: `tools/literature.py` through
`scripts/lit_wrap.py`, which tries SIMBAD at Harvard then Strasbourg and, because DIPLO was not installed for this
analysis-only run, takes the star position from the slice sample and VSX from VizieR B/vsx (the same catalogue). ADS and
the VizieR target lists answered (Harvard copy); a retry on VizieR's Strasbourg copy gave HTTP 404, so the Harvard results
are kept. Write-up by hand: the Platform draft miscounted (it said 1 of 76 instead of 1 of 16).

## Suggested test improvements
none. (The looser upside-down condition is already in `tools/gaia_edgeon` since 5 Dec; this run adds no new weakness, and
its one published pair is not a star that rule changes.)
