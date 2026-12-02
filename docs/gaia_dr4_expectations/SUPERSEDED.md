# Older Gaia DR4 forecasts that were replaced (written 2 Dec 2026, before the release)

Forecasts are append-only. Where a later forecast replaced an earlier one, the earlier one stays on record and is
listed here with the date and the reason, so nobody has to guess which number counts. **The "counts" column is the
one to score DR4 against.** The 26 Nov 2026 numbers come from `discovery-gaia-dr4/companion_predictions.md` in the
project files, which is left unchanged.

| Star | Older forecast (date) | Counts now | Why it changed |
|---|---|---|---|
| Trinity (TIC 167304040, TTC-0005) | Wobble of about 3.4 mas from a "~9 yr" timing cycle (26 Nov) | Case P3 (2 Dec): DR4 again lists an acceleration or long orbit; no loop size. P1 and P2 unchanged | Old ASAS timings (2000-2009) showed a 15.9-year orbit, not 9; the loop size depends on the third star's light, which is unknown, so 28 Nov made no size forecast. P3 adds a test that can fail |
| Carousel (TIC 300560295, TTC-0006) | Wobble of about 8.5 mas, "acceleration or long-period orbit" (26 Nov); loop 6.2-7.1 mas and speed swing 11.1-11.8 km/s (P1, P2, 28 Nov, marked withdrawn on the case page) | P4 (loop 6.6-7.5 mas, most likely 7.0) and P5 (11.1-11.9 km/s) | The fitted three-star model gave the orbit and the bright star's 85.5% share of Gaia's light, which shrinks the loop from the 26 Nov dark-star figure; P4 and P5 widened P1 and P2 |
| Metronome (HD 34001, TTC-0002) | Wobble of about 2.1 mas (26 Nov) | P4 (1.2-2.2 mas, most likely 1.6) | 2.1 mas assumed a dark third star; P4 runs the fit through Gaia's scan pattern with the third star's light share left free. 2.1 sits inside P4's range |
| Jitter (EBLM J0629-67, TTC-0004) | "Not predictable from a clean orbit", weakest test (26 Nov) | P1-P3 (28 Nov): 905-908 day orbit, loop 0.85-1.1 mas, speed swing 9.5-10.5 km/s | The 28 Nov orbit fit made a forecast possible |
| Huddle (NLTT 51361, TTC-0034) | "230 d" orbit (struck through in TTS-0074 on 29 Nov) | P1: 318-326 days | The 29 Nov correction after refitting |
| Anchor (BD+70 1123, TTC-0027) | Undated line "Gaia DR4 should show the 2.8-year orbit" (28 Nov, in `follow_up` and `next_steps`) | Case P1 (2 Dec): 1,028-1,052 days, loop up to about 4.3 mas if the third star is dark | A dated, checkable forecast replaces the undated line |

**Dark-star minimum versus the case-page range.** `searches/TTS-0074/README.md` lists "at least" wobble sizes for a
*dark* third star; the case pages give ranges for a third star that *shines*, which shrinks the loop. The two
numbers answer different questions, so a case-page range can sit below the TTS-0074 figure without either being
wrong. Compare only like with like: Huddle 4.3 mas dark against 1.7-3.6 mas shining, Glare 5.0 against 2.8-4.4,
Chorus 5.8 against 2.2-7.2. A DR4 loop above the case-page range points to a darker third star.
