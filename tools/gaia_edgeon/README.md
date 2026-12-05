# Gaia edge-on-orbit eclipse hunts: helper scripts and rules (fixed 5 Dec 2026)

Used by the hourly line B24 (slices TTS-0165, 0169, 0170, 0172 to 0175 and the next, B24f). These are sorting rules for a
hunt, **not DIPLO gates**: nothing is passed or failed by them, they decide which stars get looked at first.

**How the next slice uses this.** Copy the scripts of the latest slice as before (`searches/TTS-0175/scripts`), then copy
`tools/gaia_edgeon/scripts/{cat40,classify,s05}.py` over the three files of the same name, and set `TT_REPO` to your clone
of derek/transit-trials if it is not `/home/user/transit-trials`. `helpers.py` is imported by those three files; tests are
in `tests/test_gaia_edgeon_helpers.py`.

## Fix 1: catalogue cross-match reads the TESS Ten Thousand and SuperWASP lists
Before: `cat40.py`/`classify.py` read the Prsa+2022 TESS list, VSX and the TOI/TCE lists, matched on period. Missed a
published eclipsing binary in 3 slices (TIC 407586428 in TTS-0173, 309706522 in TTS-0174, 359849910 and 299351145 in
TTS-0175); only `tools/literature.py` caught them. Now `helpers.known_eb_lists()` matches by TIC number or 3" position
(never period alone) against the Kostov+2025 vetted list (VizieR J/ApJS/279/50 **table3**; table2 is only the target list) and
the SuperWASP false-positive catalogue (J/MNRAS/488/4905 table2). Source: VizieR Harvard copy first, Strasbourg second, the
mirror used is written to `xmatch_source`. If neither answers the star is `UNMEASURED` and cannot be called uncatalogued.

Replay on slices 0173-0175 (every star that dipped at Gaia's period, 67 stars, all read from the Harvard copy): 4 stars in
the lists, the same 4 the literature look-up had found by hand; 3 of them had been classed as leads ("uncatalogued") by the
old cross-match (309706522, 359849910, 299351145) and 1 as known only because the look-up caught it (407586428). Nobody
else matched.

## Fix 2: the upside-down condition of the triage rule
Before: real-sky chance p <= 0.05, upside-down chance p > 0.10, >= 3 eclipses at 3 sigma. The flipped copy of a real
eclipsing pair also gives a shallow peak, so strong real pairs failed on that condition alone. Now the upside-down condition
is "p > 0.10 **or** the flipped search score is at most half the real score" (`helpers.passes_triage()`). The limit 0.5 was
chosen before the replay as "clearly weaker", not tuned (the replay's flipped/real ratios fall in 0.12-0.38 for the stars
that gain and 0.92-2.2 for the rest, so any limit between 0.4 and 0.9 gives the same stars).

Replay on slices 0172-0175 (`data/step3.jsonl` of each, 70 matching stars, same real and flipped numbers as the slice used):

| | passed the rule | of them, 0173-0175 |
|---|---|---|
| old rule | 33 | 30 |
| new rule | 42 | 38 |

The 9 stars that now pass: 233095433 (0172, published Gaia SB1 at the same period), 161688036, 313386191, 258954036,
293435756 (0173), 206882114, 342475912, 446866696 (0174), 176488735 (0175). 4 other stars that failed only on the old
condition still fail (115323006, 138100714, 197601002, 260925982: flipped peak about as strong as the real one or stronger).
The odd/even downgrade rule (more than 20% difference) is unchanged and still applies to the stars that gain.

**Chance rate, flipped copies.** The new rule applied to the upside-down copies (flipped copy as the "signal", real copy as
its control) lets 0 of 70 through (old rule: 0 of 70; the eclipse-count condition is not applied to flipped copies, so this is an
upper bound for the pass count). The upside-down search itself matched Gaia's period in 0 of 84 (TTS-0173) and 0 of 159
(TTS-0174) stars, 3 of 103 (TTS-0172: 233095433 and two others) and 3 of 160 (TTS-0175, none of them real matches), so the
chance rate was measured on these four slices only; slices 1-4 (TTS-0152, 0165, 0169, 0170) have no saved step-3 file
and were not replayed. 95% range for 0 of 70: under 3/70 (4.3%).

Caveat: 9 more stars among 70 is a sorting-order change, not new evidence that they are eclipsing pairs; they are still leads.
