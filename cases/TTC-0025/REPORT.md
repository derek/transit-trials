# TIC 289623211.01 "TIC 289623211" (TTC-0025)

**Result:** a faint dip every 2.3 days on a nearby red dwarf passes every vetting test we could measure, but its false-positive probability is 9.5% and two checks are open, so it is an unconfirmed signal, not a candidate.

**Status:** An unconfirmed signal, not a candidate. Not ruled out, not confirmed, not submitted anywhere.

This small red star, 135 light years away, dims by 0.05% every 2.30312 days. Our first planet search flagged it
on 25 Nov 2026 as a weak lead. On 28 Nov we put it through the full set of vetting tests as part of an audit of
old decisions.

It passed every test that could be measured. The TESS images put the dip on this star and exclude every
neighbour bright enough to cause it. The dip's length fits the star's density. An independent vetting package,
LEO-Vetter, raises no flag. When the schedule is fixed from one half of the data, the dip shows up on time and at
the same depth in the other half.

It is still only an **unconfirmed signal**, for three reasons. The false-positive probability from TRICERATOPS is
9.5%, against the 1.5% a Strong candidate needs. The dip is too shallow for the shape test, which could not be
measured. And the search score that looks at each observing season separately is below its cutoff, so the
detection rests on the all-data score alone. A dip this shallow, on a star watched this long, is also where a
faint leftover instrument pattern could hide.

NASA has not listed it as a candidate. NASA's own search of this star flagged only an unrelated signal, which was
later labelled a false positive.

## Numbers

- **Period:** 2.30312 days (source: `searches/TTS-0056/data/leads_deep.json`)
- **Dip depth:** 520 ± 43 ppm (0.05%), 341 dips over 37 TESS sectors (source: `searches/TTS-0056/data/leads_deep.json`)
- **Dip length:** 0.97 hours (fit) (source: `searches/TTS-0056/data/leads_deep.json`)
- **Size if on the star:** about 0.77 ± 0.08 Earth radii (radius ratio 0.0228 ± 0.0023 times a star of 0.31 solar radii) (source: `searches/TTS-0056/data/leads_deep.json`)
- **Star:** red dwarf, 0.31 solar radii, 0.29 solar masses, 41.4 parsecs (135 light years) away (size and mass from its infrared brightness and Gaia distance) (source: `searches/TTS-0056/data/leads_deep.json`)
- **TRICERATOPS FPP:** mean 0.095 over 20 runs (range 0.089 to 0.100); NFPP 0.00044 (0.00042 to 0.00047) (assumes the dip is real and a typical target) (source: `data/triceratops_20runs_2026-11-28.json`)
- **Search score:** all-data score 38.4 (cutoff 14.86); per-season score 10.2, below its cutoff of 12.0 (source: `searches/TTS-0056/README.md`)

## Tests

| Test | Outcome | What was measured |
| --- | --- | --- |
| known | info | Not a TOI or CTOI, not a NASA confirmed planet and not in the T16 list (lists fetched 26-28 Nov 2026). NASA's 2-minute search flagged this star three times, each time at an unrelated period of 884.9 days (no simple ratio to 2.30312 days), and the ExoMiner++ catalogue labels those detections false positives. MAST holds no TESS-SPOC full-frame detection report for the star (fetched 28 Nov 2026). No paper names this signal (literature/literature_lookup.json). |
| null_run | caveat | The all-data search score is 38.4 against a cutoff of 14.86 set from upside-down light curves. The score that takes each season separately is 10.2, below its cutoff of 12.0, so the detection rests on the all-data score alone. |
| odd_even | pass | Odd dips 444 ± 61 ppm, even dips 596 ± 60 ppm: 1.8 sigma apart, within the limit. |
| secondary | pass | Half-way between dips: -12 ± 43 ppm, nothing there. |
| seasons | pass | Seen in all four observing seasons (signal-to-noise 5.6, 3.6, 6.5, 7.9). |
| rotation | pass | No brightness cycle related to the dip; the strongest is a very weak one near 9.5 days. |
| density | pass | The dip's shape implies a star of density 8.8 solar; we measure 9.7 ± 0.9 from its brightness and distance. |
| shape | unmeasured | The dip is too shallow for the light curve to rule out a large grazing body. |
| pixels | pass | In the TESS images (37 sectors) the target is the best source of the dip; the next-best star fits worse by Δχ² 15.2. |
| faint_neighbour | pass | 3 catalogued stars near the target are bright enough to cause the dip if they were eclipsed; the pixels exclude all 3. A second method, measured on 7 neighbours farther out, excludes all 7. |
| aperture | unmeasured | Recorded only. The dip is too weak to tell on-target from one pixel away (score 0.66 ± 0.52). |
| holdout | pass | Recorded only (a new check, not yet scored). With the schedule fixed from one half of the data, the other half shows the dip on time in both directions: signal-to-noise 8.0 and 7.5, at 0.91 and 0.98 of the fitted depth. |
| second_vetter | pass | LEO-Vetter raises no false-alarm or false-positive flag. |
| fpp | caveat | TRICERATOPS FPP 0.095 as the mean of 20 runs (range 0.089 to 0.100), NFPP 0.00044 (0.00042 to 0.00047). The first is above the 0.015 line for a Strong candidate; the nearby-star part is below its 0.001 line. Nearly all of the 9.5% is one case: a planet circling an unseen companion star bound to the target (9.2%). Not a rejection. Assumes the dip is real and a typical target. Run on 28 Nov 2026 (UTC). |
| companion | pass | Gaia RUWE 1.14, no orbit, acceleration or eclipse solution, and no sign of a blended second star. |
| gaia_rv_scatter | unmeasured | Gaia publishes no usable speed measurement for this star. |
| gaia_eb_neighbour | pass | No Gaia eclipsing binary within 2 arcminutes. |

## Caveats

- The dip is 0.05% deep. On a star watched for 37 sectors, a faint leftover instrument pattern could add up to something this small, and the false-positive calculation does not test for that. The held-out check speaks against it, but that check is new and has not been scored yet.
- The per-season search score is below its cutoff.
- The shape test could not be measured, so a large body grazing the star's edge is not excluded by the light curve alone.
- An unseen companion star bound to the target is not excluded. If the dip were on such a companion, the body would be larger than stated.
- This star's results prompted a change to how candidate lists are built (docs/MOTIVATED_BY.md), so it stays an unconfirmed signal until new data confirms it.

## Next steps

- Score the held-out check on known planets and false positives, so its pass here can count.
- A sharp image of the star would show or exclude a close companion, which is most of the 9.5%.
- We send nothing to ExoFOP or anyone else without Derek's go-ahead.

## Where the numbers come from

- `searches/TTS-0056/data/leads_deep.json`: every test above, from the run of 28 Nov 2026 (`searches/TTS-0056/scripts/leads_deep.py`).
- `data/triceratops_20runs_2026-11-28.json`: the 20 false-positive runs, copied from that file so the case page can chart them.
- `literature/literature_lookup.json`: the scripted look-up of earlier work (`tools/literature.py`).
- `figures/fold_run1.png`: made by the first search (`cases/TTC-0007/`), which first flagged this star.
