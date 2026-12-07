# tools

Shared code, one module per job. Cutoffs are never written in here; they come from `../calibration/`.

| Module | What it does |
| --- | --- |
| `transit/` | **The shared search toolkit**: data, search, gates, deep tests, verdicts, reports, in one tested package ([docs/TOOLKIT.md](../docs/TOOLKIT.md)) |
| `gates.py` | Periodic-signal triage gates G0-G4, fail-closed, driven by `calibration/periodic_gates_vN.yaml` (v3 adds one search cutoff per score type) |
| `frozen.py` | Checks that frozen cutoff files haven't changed and the registry is append-only; `--add` registers a new version |
| `ml_opinion.py` | NASA's ExoMiner++ score for a case's signal (information only, the peer of TRICERATOPS): finds NASA's detection at our period, runs NASA's container, writes `data/ml_opinion.json` and the case.yaml lines |
| `nasa_leftovers.py` | Chooses stars for the NASA leftovers hunts: stars NASA's full-frame search flagged that never became a TOI or CTOI. Its screen settings only pick which stars to search; DIPLO judges every signal ([PROCESS_GUIDE](../docs/PROCESS_GUIDE.md), Step 3) |
| `blindkit.py` | Blind-test kit: reads only allow-listed Gaia tables, strips names from pre-DR4 inputs, seals predictions (SHA-256 registry in `docs/blind_tests/`), scores them by a fixed rule, keeps the calibration log ([docs/BLIND_TESTS.md](../docs/BLIND_TESTS.md)) |
| `hunt_kit.py` | Hourly hunts' light curves: which stars have TESS-SPOC / QLP files, our own TESScut photometry on the target's pixel for the rest, and a loader so DIPLO's vetting sees the same curve (ops/hourly/RUNBOOK.md section 2). Measures only |
| `hunt_queue.py` | The hunt queue in [hunts/](../hunts/README.md) (replaced the ledger, 6 Dec 2026): picks this hour's work (2 / 1 / 1 slots), claims it with a small PR, finishes it, adds queue, hunch and finding files, lists finished searches from their READMEs, checks the files. `hunt_queue_import.py` is the one-off ledger import |
| `steward.py` | The hourly DIPLO steward ([docs/STEWARD.md](../docs/STEWARD.md), 6 Dec 2026): reads DIPLO's roadmap and idea files, open pull requests in both repositories and `hunts/findings/`, and says what to start, what is stuck, what a release left undone and which recurring finding needs a DIPLO idea file. Read only; the scheduled run acts on it |
| `ledger_archive.py` | Moved old "Done" lines of the hourly ledger into `LEDGER_DONE_ARCHIVE.md` beside it; leaves the retired ledger alone since 6 Dec 2026 |
| `provenance.py` | Writes `provenance.json` (git commit, input and cutoff hashes, packages, model) next to a run's output |
| `lccache.py` | Snapshot of the project's shared download cache ([docs/data-cache.md](../docs/data-cache.md)) |
| `verdicts.py`, `verdicts/tests.csv` | Snapshot of the shared test-results table and its fixed test names ([docs/verdicts.md](../docs/verdicts.md)) |

`lccache.py` and `verdicts.py` are copies taken on 26 Nov 2026. The working versions live in the project's shared-data folder; refresh these copies when they change.
