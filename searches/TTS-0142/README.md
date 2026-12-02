# TTS-0142: TOI-4505.01 (TIC 150299840) re-tested before Gaia DR4 (Unconfirmed signal)

**In plain words:** TOI-4505.01 is a NASA planet candidate from 2021: a dip the size of a large Jupiter every
19.47 days on a bright, hot (about 7,000 K), fast-spinning star that Gaia classes as pulsating, and that Gaia DR3
sees tugged by an unseen companion. We re-tested it with our toolkit ahead of Gaia DR4. **The dip is real, sits on
the target star and fits the star's size, but pulsations put two tests outside their cutoffs, the false-positive score (7%) is not under the 1.5% line, and the
companion Gaia sees is not explained.** It stays an
Unconfirmed signal. Case page: [TTC-0041 (Tremor)](../../cases/TTC-0041/).

Run 2 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for the project lead, one of five well-studied NASA
candidates taken through the full case process before Gaia DR4. Verdict rows: sample `TTS-0142_toi-4505` in the
shared verdicts table.

## What was run

| | |
|---|---|
| Star | TIC 150299840 = TOI-4505 = TYC 8894-472-1 = Gaia DR3 5481734177988936576, T 10.4, 416 pc |
| Step 1 | `diplo TIC150299840 --period 19.472 --config full` (DIPLO 0.2.0, the version pinned when the run started; config `full@1`: search, same search upside down, cheap gates `periodic_gates_v7`). Output `diplo/` (report, results, DIPLO's own provenance, run log). Light curves: TESS-SPOC and SPOC, 33 sectors (1-13, 28-36, 38-39, 61-69); sectors 87-98 have no SPOC light curve yet |
| Step 2 | `scripts/deep.py`: the run stops after the quick tests (size over 8 Earth radii; flatness), so, as for Goliath (TTS-0041) and Outsize (TTS-0114), the unchanged deep tests were run anyway: `pipeline.deep_periodic`, `deep_tests_v8`, TRICERATOPS always on (20 runs). First attempt (`data/deep_attempt1.json`, `.log`): TRICERATOPS came back not measured, because its look-up of TESS cut-outs at MAST stalled ("max retries exceeded"), and the Kepler/K2 look-up failed the same way. Second attempt a few hours later, same script and inputs (`data/deep.json`, `data/deep.log`): every test gave the same result and TRICERATOPS ran. The second is the result used |
| Step 3 | `scripts/leo_why.py`: LEO-Vetter re-run with the same inputs and its own verbose output, to see which rule fired. Output `data/leo_metrics.json` |
| Step 4 | `scripts/dr4_numbers.py`: what Gaia DR4's speeds could detect on this orbit. Output `cases/TTC-0041/predictions/gaia_dr4.json` |
| Step 5 | ExoFOP record (trimmed: observer names removed) `data/exofop_150299840.json`; literature look-up in `cases/TTC-0041/literature/` |
| Step 6 | `scripts/record.py`: verdicts rows |

## Results

| Test | Result |
| --- | --- |
| Search | Dip every 19.4722 d, score 37.8 against this star's upside-down cutoff 14.9; 38 dips |
| Quick tests | 11 of 13 within cutoffs. Outside: flatness (23.4; red-noise version 2.99 with leftovers over 3% of the dip) and planet size (15.2 Earth radii with the TIC radius, cutoff 8) |
| Density | Pass: fit 0.33 ± 0.06 solar against the star's 0.23 ± 0.03; eccentricity 0.12 or more would close the gap |
| Shape | Pass: flat-bottomed (large body Δχ² 101; V shape Δχ² 629) |
| Pixels | Pass: target is the best host (40 sectors); aperture test like a fake on the target; both bright-enough neighbours excluded |
| LEO-Vetter | FP flag "significant secondary". It fires because the correlated-noise ratio is 3.8 (rule: any value over 1.8) and the secondary-to-ternary margin is −0.998 against a limit of −1; the bump is at phase 0.25, S/N 4.1, below a positive bump of 5.9 |
| Held-out | Pass (recorded only): S/N 18.9 in the weaker direction |
| Gaia | RUWE 2.48; acceleration solution (Acceleration9); speed scatter 7.06 km/s per visit (cutoff 8.42); variable, class DSCT/GDOR |
| TRICERATOPS | FPP 0.072, mean of 20 runs (range 0.0001 to 0.20), NFPP 0; planet on target 61%, planet on a companion 30% (second attempt; the first, `data/deep_attempt1.*`, was not measured because MAST stalled) |
| NASA lists | TOI-4505.01; NASA's full-frame search also flags it (sectors 56-69, P 19.4715 d, MES 35.4) |

Size from the fit: radius ratio 0.0660 ± 0.0013 on 1.86 solar radii = 13.4 Earth radii.

## Rerun

`NUMBA_NUM_THREADS=1 python searches/TTS-0142/scripts/deep.py searches/TTS-0142/diplo/results.json OUT.json`
(about 2 hours on one core: pixels 15 minutes, TRICERATOPS' 25 runs most of the rest).
Light curves come from MAST through `lccache`; nothing bulky is committed.

## Suggested test improvements

- The flatness test and LEO-Vetter's secondary rule both fail on pulsating stars whatever the dip is (here the
  correlated-noise ratio alone sets LEO's flag). This is the known pulsating-star weakness already slotted for
  DIPLO 0.6; this star is one more example, not a reason to tune anything to it.
- When an archive stalls, TRICERATOPS waits a long time before giving up (about 10 minutes here). A time limit with
  a clear "not measured: MAST did not answer" would save a run.
