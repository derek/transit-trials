# Data for the single-transit search (2026-11-26)

| File | What |
|---|---|
| targets.csv | the 12,820 Sun-like dwarfs searched (TIC columns + number of TESS-SPOC sectors) |
| triage_A1.csv | every event with SES >= 12 that passed gates K/C/P, both runs (dip = real, inv = upside-down null), with the asteroid gate result and SkyBoT mode |
| inject.csv | 600 fake single transits: depth, duration, whether found, first failed gate |
| pix.json | TIC 193980106 pixel host fit, control and null |
| fit.json | TIC 193980106 transit fit, own stellar parameters, period estimate, allowed-period windows |
| neighbours_s83.csv | depth at the event time in 11 nearby TESS-SPOC light curves |
| events.jsonl.gz | all search events SES > 5 (up to 30 per star), both runs |
| gaia_rv_bd.txt | rough Gaia RV limit on a brown-dwarf companion |

Not included (over 5 MB): triage_all.csv (16 MB, every event SES >= 7 with all gate metrics). Regenerate with scripts/fetch.py -> scripts/run_search.py -> scripts/triage.py
-> scripts/astgate.py; copies are in the project folder discovery-tess-planets/single-transit/data/.
