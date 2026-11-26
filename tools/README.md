# tools

Shared code, one module per job. Cutoffs are never written in here; they come from `../calibration/`.

| Module | What it does |
| --- | --- |
| `gates.py` | Periodic-signal triage gates G0-G4, fail-closed, driven by `calibration/periodic_gates_vN.yaml` |
| `frozen.py` | Checks that frozen cutoff files haven't changed and the registry is append-only; `--add` registers a new version |
| `provenance.py` | Writes `provenance.json` (git commit, input and cutoff hashes, packages, model) next to a run's output |
| `lccache.py` | Snapshot of the project's shared download cache ([docs/data-cache.md](../docs/data-cache.md)) |
| `verdicts.py`, `verdicts/tests.csv` | Snapshot of the shared test-results table and its fixed test names ([docs/verdicts.md](../docs/verdicts.md)) |

`lccache.py` and `verdicts.py` are copies taken on 26 Nov 2026. The working versions live in the project's shared-data folder; refresh these copies when they change.
