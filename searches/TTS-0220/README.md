# TTS-0220: deep tests on TIC 230396132 at 16.037 days

**Result: ruled out. The faint 16-day dip on TIC 230396132 fails two of the expensive vetting tests: it lasts far too
long for a body orbiting this small star, and LEO-Vetter flags it as a likely false alarm (noise). No candidate.**

Follow-up Q-0020, queued by [TTS-0147](../TTS-0147/) (2 Dec 2026). Run 6 Dec 2026, about 4:40 to 5:15 PM Pacific, by
Claude (model `claude-opus-5-5`) on DIPLO 0.10.0 with the newest shipped cutoffs (`periodic_gates_v10` for the quick
gates, `deep_tests_v13` for the deep tests). TRICERATOPS was not run (hourly runs never run it, and it is not needed
for a signal that is already ruled out).

## The signal
TIC 230396132 is a red dwarf (3,820 K, 0.58 times the Sun's radius, about 97 parsecs away, TESS magnitude 12.18).
TTS-0147 saw it dim by about 420-530 parts per million (about 0.05%) for about 5.7 hours every 16.037 days. It passed
every cheap test but only just cleared the noise bar (score 14.96 against 14.86), and TTS-0147 gave two warnings: the dips
looked about 1.8 times longer than a planet's could be on this star, and the TIC says 63% of the light in its pixels
comes from other stars.

## What we did and found
1. **Still on no list.** `tools/prefilter.py` finds the star on none of the lists it reads (TOI, CTOI, NASA lists, T16,
   the Gaia DR4 transit, eclipsing-pair, compact-companion and wobble lists, eclipsing-pair catalogues, SIMBAD).
   Copies that answered: VizieR Harvard, SIMBAD Harvard, Heidelberg and ESA Gaia (`data/prefilter_sources.json`).
2. **Re-checked on today's toolkit.** TTS-0147's stored signal, measured again on DIPLO 0.10.0, still passes every quick
   gate of `periodic_gates_v10`, including the newer upside-down check (score 1.35 the other way up, bar 7)
   (`data/retriage.json`).
3. **Deep tests** (`scripts/deep.py`, output `data/deep.json`, log `data/deep.log`):

| Test | Outcome | What it measured |
|---|---|---|
| Star density (`stellar.density_match`) | **fail** | The dip's shape says the star would be 0.37 times as dense as the Sun; the star is 2.98 times. The dip allows 0.18-1.47 (3 sigma). In plain words: the dip lasts far too long for something circling this small, dense star on a round orbit; an orbit would need to be very stretched (eccentricity at least 0.60) to explain it. |
| LEO-Vetter (`vet.leo`) | **fail** | Flagged as a false alarm (FA=True): the dip pattern looks like noise. |
| Pixel test (`pixel.host`) | unmeasured | The check could not recover a fake dip planted on the target, so it cannot say which star dims. Our own photometry sees the dip at only 3.1 times its scatter (5 needed). |
| Held-out data (`holdout.split_half`) | unmeasured (record only) | The kept half of the data alone does not give the signal back. |
| NASA's full-frame report (`known.ffi_tce`) | none | No TESS-SPOC full-frame detection report for this star at MAST (fetched 2026-12-07T00:56:43Z UTC). |
| Gaia flags (RUWE, companion, eclipsing pair, radial-speed scatter) | not flagged | Gaia's size for the star (0.589 Sun radii) agrees with ours (0.575). |
| TRICERATOPS | unmeasured | Not run: hourly runs never run it; not needed once ruled out. |

4. **Odd and even dips** (`scripts/oddeven2p.py`, `data/oddeven2p.json`). DIPLO's own odd/even measurement showed odd
   dips much shallower than even ones, so we asked whether the real period might be 32 days. Measuring each of the 48
   dips one by one: even cycles 484 ± 68 ppm, odd cycles 250 ± 72 ppm, 2.4 sigma apart. The same measurement at three
   decoy points in the cycle (a quarter, half and three quarters of the way round, where there should be nothing) gives
   differences of 1.2, 3.3 and 0.3 sigma, so a 2.4 sigma difference is within what this light curve's noise produces.
   Inconclusive; it does not change the verdict.

**Verdict: Ruled out** (density mismatch and LEO-Vetter false-alarm flag). Most likely noise, possibly helped by light
from a neighbouring star; the pixel test could not say which. Verdict rows: run `follow-up-TTS-0147` in the shared
verdicts table (`scripts/record.py`; one row per test plus TRICERATOPS as unmeasured).

## Data sources
TESS light curves through `lccache` (shared cache, then MAST), the same data TTS-0147 searched. Gaia: ESA's archive; its
quick (sync) service returned HTTP 503 and its queued (async) service of the same archive and data release answered.

## Hunch
Hunch: none this run.

## Suggested test improvements
None. The cheap duration gate (G4_dur) let this signal through at 1.78 times the expected length (bar 2.0), and the
deep density test then caught it, which is how the two tests are meant to share the work.
