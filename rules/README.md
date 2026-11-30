# Transit Trials rules and configs for DIPLO (0.2 and later)

DIPLO measures; these files decide what the measurements mean for this project.

- `gauntlet.yaml`: the project's rules for turning DIPLO's measurements into a tier (Strong candidate, Vetted,
  Weak candidate, Unconfirmed signal, Ruled out). Rules only read measurements; something not measured never
  counts as a pass.
- `tt-quick.yaml`, `tt-full.yaml`: the project's configs. DIPLO's shipped `quick` / `full` config at version 1,
  judged by `gauntlet.yaml`, with the website's `case.yaml` written too. Run as
  `diplo TIC... --config rules/tt-full.yaml` (or `tt-quick.yaml`, no TRICERATOPS).

All three are **frozen** (registered in `calibration/REGISTRY.csv`, checked by `tools/frozen.py`). A change is a
new file (`gauntlet_v2.yaml`, `tt-full_v2.yaml`) and a judging change: deep scorecard, never get worse, a line in
docs/DECISIONS.md. They are byte-for-byte the copies DIPLO tests against (derek/diplo `tests/data/`), whose
`tests/test_rules.py` shows `gauntlet.yaml` gives exactly the old built-in tier on 20,000 planted cases.
