# DIPLO: the Transit Trials toolkit as a stand-alone download

**DIPLO** (working name: **D**ip **I**nvestigation **P**ipeline for **L**ight-curve **O**bservations, after
Diplodocus) is the project's transit-vetting toolkit (`tools/transit`, [TOOLKIT.md](TOOLKIT.md)) packaged so
that anyone can install it and run it on their own computer. It is being built in steps (28 Nov 2026):

| Step | What | State |
| --- | --- | --- |
| 1 | Installable package; frozen cutoff files shipped inside it; version stamp without git | done |
| 2 | One command, `diplo`: give it a TIC (and optionally a period), get a folder with an automatic tier, a test table, a TRICERATOPS score, plots, `case.yaml` and a plain report | next |
| 3 | Slow real-star scorecard for steps 1 and 2 | next |
| 4 | Downloads kept in a folder on the user's own computer; one copy of the data-cache code; the project's verdicts table optional | planned |
| 5 | Guide for newcomers, a worked example (Outpost, TIC 402710280) with its expected answer, a fresh-install test | planned |

## Install (step 1)

```bash
pip install "git+https://github.com/derek/transit-trials"
diplo-setup          # once: makes TRICERATOPS's pytransit import under numpy 2
python3 -c "import transit; print(transit.__version__)"
```

The install brings in standard science libraries (numpy, scipy, astropy, numba, batman, TRICERATOPS and
others), about 1 GB in a fresh environment. TRICERATOPS asks for an old version of one of its parts
(pytransit 2.2) that no longer imports with numpy 2; `diplo-setup` edits that installed part so it does,
the same fix the project's own runs use. Without it the false-positive test is *not measured*. `pip install "diplo[leo] @ git+https://github.com/derek/transit-trials"` adds LEO-Vetter; without it
that test is reported as *not measured*.

## What is in the package

- `transit`: the search, the vetting tests and the report writer, exactly as the project runs them.
- `gates`, `vetting_gates`, `lccache`: the cheap gates and the data cache the toolkit uses.
- `transit/_calibration`: a copy of the frozen cutoff files in `calibration/`, unchanged
  (`transit.paths.CAL_DIR`). The environment variable `DIPLO_CALIBRATION` can point to another folder.

Not in it: cases, the website, the project's verdicts table, scheduled searches or anything in the project
folder. Nothing is sent anywhere: results stay on the user's computer.

## Rules that still apply

Results are candidates, never planets, and nothing is called "validated". An outage, missing value or
empty input is *not measured*, never a pass. The tier words are those of the project's
[tier ladder](PROCESS_GUIDE.md#tier-ladder-27-nov-2026).
