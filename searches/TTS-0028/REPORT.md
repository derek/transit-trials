# Circumbinary search, second try: a clock corrected for the star's swing

*Run 2026-11-26/27 by Claude (model claude-fable-5-2) for Derek. Every number here is recomputed from the files in `data/` by `scripts/summarize.py`; see [numbers.md](numbers.md).*

## In plain words

The first [circumbinary hunt](../circumbinary-hunt-2026-11-26/REPORT.md) looked at 282 eclipsing binaries for planets that circle **both** stars, and found nothing. It also missed the one planet known to be in that sample, TOI-1338 b (confirmed by Kostov et al. 2020), scoring it 23.7 against a cutoff of 24.1. This run asked why, fixed the method in the shared toolkit, and searched the same 282 binaries again.

**Why it was missed.** Three things, in order of importance:

1. **The dips do not keep time.** A planet around one star crosses it like clockwork. A planet around two stars crosses a star that is itself swinging around its partner, so each crossing comes early or late. TOI-1338 b's ten crossings scatter by about 15 hours around any steady rhythm. The usual search stacks dips at a fixed rhythm and cannot add these up; the first hunt instead looked for each dip alone, and each one alone is weak.
2. **The eclipse cut-out threw away good data.** Many binaries show a smooth brightness wave between eclipses. The old cut-out compared with one flat level and removed the whole low half of that wave: a median 23% of each light curve. It now follows the wave and removes 10.6%.
3. **Deep dips were discarded as bad points.** Anything more than 20 times the noise below normal was clipped. That would remove a large planet's dip (it removed Kepler-16 b's in testing).

**The fix.** We know exactly where the star is at every moment, because the binary's own eclipses tell us. So we move every timestamp by where the star was ("corrected clock"). On that clock the crossings line up again and the ordinary search can add them. One number is unknown, how big the star's swing is, so the search tries a range of swing sizes, capped by physics so it cannot shuffle dips freely to make a signal.

![TOI-1338 b on the ordinary and the corrected clock](figures/toi1338_clock.png)

*The known planet TOI-1338 b. Left: its ten passages stacked on the ordinary clock smear over a day. Right: on the corrected clock they stack into one clean dip.*

## Does it find known planets?

| Planet | Data | Found? | Our signal | Note |
|---|---|---|---|---|
| TOI-1338 b | TESS | **yes** | 30.3 (cutoff 19.38), 10 passages, period 94.14 d | the one missed before |
| Kepler-16 b | Kepler | yes | 92.8, 6 passages | |
| Kepler-38 b | Kepler | yes | 18.5, 11 passages | a 0.03% dip |
| Kepler-64 b | Kepler | yes | 18.0, 10 passages | |
| Kepler-47 b | Kepler | no | a 22.4 signal at 46.6 d, not the published 49.5 d | outside our 3% period match, so not counted |
| Kepler-34 b, 35 b, 453 b, 1661 b | Kepler | no | | three or fewer usable passages, or dips the steady-orbit model does not fit |
| Kepler-413 b | Kepler | no | | its orbit tilts back and forth, so it crosses only now and then |

"Found" means the strongest signal that passes every gate sits within 3% of the published period. The Kepler stars were not part of the 282-star sample; the 19.38 cutoff belongs to the TESS sample, and Kepler-38 b and 64 b would sit just under it. TIC 172900988, the other circumbinary planet host found with TESS, shows a single passage in the TESS data, so no search for repeating signals can test it.

## The 282 binaries again

270 of the 282 could be searched (12 not measured: 6 with too short a time span, 5 with too little data left after cleaning, and TIC 64143368, which has only a QLP light curve that the toolkit does not read).

The cutoffs come from running the identical search on the same stars upside down, where no planet dip can exist: the strongest upside-down signal sets the bar. It is 19.38 for signals with 5 or more passages and 51.7 for 3-4 passages. The second is very high because flares, seen upside down, look like deep dips; in practice the search needs 5 passages.

Five stars came out above the bar:

| Star | What it is |
|---|---|
| TIC 260128333 | **TOI-1338 b, recovered** (30.3, period 94.14 d, swing +0.96 d). |
| TIC 140760434 | Already a NASA candidate host (TOI-1229.01); our signals are that candidate's known deep dips picked up at other spacings. |
| TIC 308851582 | Listed on ExoFOP (two community entries, which are the binary itself). Our 21.5 signal is no stronger than the strongest signal in this star's own upside-down data (21.8), so it is at this star's noise level. |
| TIC 261332760 | Signal 23.4, but this star's own upside-down data gives 28.9. Noise level for this star. Only three of its six passages show a clear dip. |
| TIC 350141132 | **A weak lead, not a candidate.** Signals of 28 to 30 against 18.8 in its own upside-down data, but at three different periods (18.6, 20.2 and 30.9 d) that cannot all be one planet, with unequal dips, on a strongly varying (4%) eccentric binary. The picture fits leftovers at the edges of the cut-out eclipses better than a planet. |

Seven more stars had strong signals that the new gate K1 recognised as signals NASA's pipeline already lists as strictly periodic (for example the second eclipsing binary in the quadruple TIC 278956474, and the blended binary on TIC 300446210 that the first hunt also met).

**Result: the known planet is recovered; no new candidate.** One weak lead (TIC 350141132) is written down for a later look.

## How sensitive is it now? (better, still modest)

We planted one fake planet in each star's real light curve, using a full two-orbit model (not the search's own shortcut), and ran the identical search. 265 stars could take one.

- Overall: **23 of 265 recovered (9%)**.
- Dips of 0.2% or deeper (Saturn to Jupiter size) with 5 or more crossings in the data: **18 of 62 (29%)**. The first hunt recovered 9-21% of single fake dips that deep.
- Dips shallower than 0.2%: 5 of 175. Below 0.1%: 1 of 102.
- With 5 or fewer crossings in the data: 1 of 104.

Where the rest were lost (187 never picked out by the search, 30 picked out but under the cutoff, 25 stopped by a gate):

- **One lone strong event hides everything else on that star.** On 114 of the 187 stars where the planted planet was not picked out, the list of signals was taken over by a single big event (a leaked eclipse, a glitch, a flare). This is the largest loss and it is fixable: mask the lone event and search again. That needs a fresh upside-down run and a new cutoff file, so it is proposed as the next step, not done here.
- Spotted, fast binaries are noisy in ways that mimic dips; most of the remaining losses are there.

So a clean result from this search means "no Saturn-or-larger planet with five or more clean passages", and even that only about one time in three.

## Limits

- Needs at least 3 passages, in practice 5.
- Assumes the planet circles steadily in the binary's plane.
- A planet whose period is a whole multiple of the binary's always crosses at the same point of the binary's cycle and is rejected as eclipse leftovers.
- Upside-down runs understate false dips from spots and eclipse leftovers, which only go down. That is why each survivor was also compared with its own star's upside-down result.

## Files

- Method: `tools/transit/circumbinary.py` ([docs/TOOLKIT.md](../../docs/TOOLKIT.md)), cutoffs `calibration/circumbinary_gates_v1.yaml`, tests `tests/test_toolkit_circumbinary.py`.
- Per-star results of the three passes: `data/*_vetted.jsonl.gz`; known planets: `data/known_answers.json`; all numbers: [numbers.md](numbers.md).
- What went wrong along the way: [PROCESS_NOTES.md](PROCESS_NOTES.md).
- Lists used for the "already known" gates: TOI list fetched 2026-11-27 03:08 UTC, CTOI list 2026-11-27 03:27 UTC, SPOC TCE file dated 2026-11-26 02:54 UTC.
- To regenerate: `python3 scripts/run_sample.py inverted|real|injected` (about 2.6 hours each on 4 cores), `python3 scripts/run_sample.py revet <pass>`, `python3 scripts/known_answers.py`, `python3 scripts/summarize.py`.
