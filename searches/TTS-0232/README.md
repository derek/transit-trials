# TTS-0232: H-184001, is the nearest Gaia DR4 wobble star (HD 121271A) fooled by its 2.24-arcsecond neighbour?


**Result: held up (by the bar written beforehand). The wobble can be explained by the neighbour; whether it is, is not measured.** The star stays an Unconfirmed signal at most.

Files: `data/` (neighbours_5arcsec.csv, orbit_row.csv, resolved_pair_row.csv, the two epoch-photometry Parquet files, brightness_check_output.txt); `scripts/` (query_tap.sh, s01_gaia_epochs.py + rr.py from TTS-0224, brightness_check.py, s03_record.py). The pair is 37.9 AU apart (Gaia's `nss_resolved_pair`).

Data: ESA Gaia TAP (gea.esac.esa.int, `gaiadr4.*`), 7 Dec 2026 (answered, no mirror needed); epoch photometry from the ESA bulk Parquet files (`searches/TTS-0224/scripts/s01_gaia_epochs.py`). 

| | Star (HD 121271A = GJ 1181 A) | Neighbour |
|---|---|---|
| Gaia DR4 source | 6176833914259261568 | 6176833918555679488 |
| G (mag) | 8.91 | 11.37 (2.46 fainter) |
| Separation | | 2.24" (about 38 AU at 16.8 pc) |
| RUWE (gaia_source) | empty | 2.28 |
| phot_variable_flag | VARIABLE | VARIABLE |

- Only one source lies within 5".
- Neighbour's share of the pair's light: 10^(-0.4 x 2.46) = 0.104, so 9.4% of the pair.
- The star's orbit row (`nss_two_body_orbit`, Orbital): P = 2001 +/- 216 d, a0 = 0.891 +/- 0.133 mas, e = 0.52, significance 6.7.
- Brightness change the neighbour would need: 0.891 / 2240 = 0.040% of the pair's light, which is 0.042 / 0.094 = about 0.42% of the neighbour's own light.
- Bar written beforehand: neighbour share at least 0.3% AND (RUWE above 1.4 or a variability flag). Share 9.4%, RUWE 2.28, flagged: **held up**.
- Gaia also lists the two stars as a bound pair (`nss_resolved_pair`, ResolvedPairAcceleration; `nss_multiplicity`), and gives the neighbour its own acceleration solution (JerkColour, RUWE 1.92 there). WDS J13550-2905 (RST 1755) lists them as a visual binary.

## Hunch follow-up
**H-184001** (raised by the Gaia DR4 scouting thread, 5 Dec 2026): "the nearest wobble star's neighbour, 2 to 3 arcseconds away, could fake the wobble if it varies or is itself a close pair". **Verdict: held up.**
- The bar was written first: the neighbour gives at least 0.3% of the pair's light AND has RUWE above 1.4 or a Gaia variability flag. Result: 9.4% of the light, RUWE 2.28, flagged VARIABLE (`data/neighbours_5arcsec.csv`).
- The wobble (a0 0.891 mas, `data/orbit_row.csv`) needs the neighbour to change by only about 0.42% of its own light. Gaia also lists the pair as bound (`data/resolved_pair_row.csv`, ResolvedPairAcceleration, 37.9 AU).
- Not shown: the neighbour's own brightness repeating every 2,001 days. That is unmeasured (Gaia covers 0.92 of one cycle), so "held up" means the neighbour can explain the wobble, not that it does.
- One star, so no fraction or range applies. The hunch stays a lead, not a finding; the star stays an Unconfirmed signal at most.

## Does the neighbour's brightness repeat every 2,001 days? Inconclusive (unmeasured)

`brightness_check.py`, output in `brightness_check_output.txt`. Gaia G-band flux from 77 visits over 1,837 days (0.92 of one cycle):

- Neighbour: scatter 1.9% against a quoted error of 0.35%; best-fit 2,001-day swing 0.64% +/- 0.06% (the quoted error is too small: chi-square 4295 for 73 degrees of freedom). The needed swing was 0.42%.
- Bright star: scatter 0.54% against 0.07%; 2,001-day swing 0.16% +/- 0.02%.

The data cover less than one full cycle, so a repeat cannot be told from a slow drift, and the neighbour (blended 2.2" from a star 10 times brighter) varies more than the bar by itself. That makes the neighbour a possible cause, not a shown one. No tier change: Unconfirmed signal at most; the planet reading is not supported.
