# TTS-0237: Pulse, does the new repeating-brightness detector hold up on stars it has not seen?

**Result: no, not yet. On a sealed set of 185 stars with settled answers, DIPLO's new repeating-brightness detector (Pulse) cut false alarms on quiet stars from 84% (the first try, TTS-0235) to 5.5%, but it failed four of its five pre-registered pass marks, so it is not trusted and does not ship.** Graded once, on 7 Dec 2026, by [`scripts/grade.py`](scripts/grade.py) against the marks in [`prereg/PREREGISTRATION.md`](prereg/PREREGISTRATION.md), which were written before any result was seen.

| Pass mark (written first) | Result on the sealed set (95% range) | Verdict |
|---|---|---|
| B1: quiet stars flagged, at most 5% | 4 of 73 = 5.5% (2.2-13.3%) | Missed by one star |
| B2: eclipsing binaries found, at least 80% | 60 of 76 = 79% (68.5-86.6%) | Missed by one star |
| B3 strict: right orbital period (within 1.5%), at least 65% | 41 of 76 = 54% (42.8-64.7%) | Failed |
| B3 lenient: right period or half or double, at least 80% | 56 of 76 = 74% (62.8-82.3%) | Failed |
| B4: spotted stars wrongly called eclipse-like, at most 20% | 0 of 24 (0-13.8%) | Passed |

Not measured (too little data): 12 of 185 stars (7 quiet, 4 binaries, 1 spotted star). They are in no count above.

## What was tested
185 stars with answers professionals have settled, shuffled and anonymised before the run: 40 detached eclipsing binaries
and 40 contact-like ones (TESS eclipsing-binary catalogue, Prsa+2022, periods 0.15-15 d), 25 rotation variables (Gaia DR3
`vari_rotation_modulation`, ESA's copy: the Heidelberg copy lacks the variability tables) and 80 quiet stars (Gaia: not flagged
variable, RUWE under 1.4, no orbit, not in the variable list; dwarfs of 4,500-6,500 K). The key stayed in the project files;
its hash is in [`data/sealed/key.sha256`](data/sealed/key.sha256) and was pushed in this pull request before the run. The
detector was frozen first ([DIPLO commit e50a5ac](https://github.com/derek/diplo/commit/e50a5ac0672320bef481303186a21facbea472f6),
cutoffs in `calibration/variability_v1.yaml`) and tuned only on a separate development set ([`data/dev/`](data/dev/)),
never on TTS-0235's 50 stars. The data are TESS light curves read through DIPLO's cache (up to six sectors per star).

## What the sealed set shows (breakdown pre-declared, no bars)
| Group | Measured | Found | Right period (strict) | Right period (lenient) |
|---|---|---|---|---|
| Detached binaries | 39 | 26 | 20 | 26 |
| Contact-like binaries | 37 | 34 | 21 | 30 |
| Spotted/rotating stars | 24 | 15 | not graded | not graded |
| Quiet stars | 73 | 4 | | |

By true orbital period: under 0.4 d, 11 of 12 found; 0.4-2 d, 22 of 24; over 2 d, 27 of 40. The longest-period binaries are
the weak spot: with one or two sectors there are only two or three cycles, and the 3-cycle rule leaves them out.
The 16 missed binaries are listed in [`data/sealed/per_star.csv`](data/sealed/per_star.csv) (misses included). Three of
the four quiet stars flagged ring at 0.15-1.9 days, in the range where binaries live, so those may be unflagged variables
rather than noise (not checked: the set is spent).

## Why the period is the real gap
Smooth, two-minimum binaries (contact-like) are found 34 of 37 times but the orbit is right (strict) only 21 times: the rule
"smooth variation means orbit = twice the spacing" is wrong whenever the star's two minima are not alike. A detached binary
with a faint second eclipse is found, but 6 of 26 get the orbit halved or doubled. The rule was tuned on 77 development
binaries and did not generalise to the sealed ones (development: 52 of 77 strict; sealed: 41 of 76).

## What this means for the star report
The chance level fix worked (false alarms 84% to 5.5%), and the box search plus period check made 2 in 3 of the found
orbits right, but a variable-star detector that names the wrong orbit for nearly half of the binaries is not ready to go
in a report. Per the pre-registration, nothing is relaxed, the sealed set is spent and not re-graded, and the detector
stays out of DIPLO's release queue.

## Suggested test improvements
- Decide the orbit (spacing or twice the spacing) from the fold's alternate minima over all sectors, not from one rule on one dispersion value; judge it on a new set.
- Let single-sector binaries show their second cycle: relax the 3-cycle rule for narrow eclipses only when both eclipses are seen twice, and quote the false alarms it adds.
- Check the four flagged quiet stars against Gaia epoch photometry before calling them false alarms.
- Draw the next set with at least 100 quiet stars: a bar of "at most 5%" is only one star wide at 73.

Files: `scripts/` (draw.py, rot_supplement.py, run_set.py, evaldev.py, grade.py), `data/dev/` (development stars and raw results), `data/sealed/` (inputs, key hash, raw results, grade.json, per_star.csv).
Detector: DIPLO branch `claude/project-thread-d6ww1f` (derek/diplo, draft pull request). Step 2 of [docs/STAR_REPORT.md](../../docs/STAR_REPORT.md); step 1 is [TTS-0235](../TTS-0235/README.md).
