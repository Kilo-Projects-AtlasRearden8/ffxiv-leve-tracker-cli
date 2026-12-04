# STATUS

## What was built

A local-first Python CLI for FFXIV players to track levequest allowances,
completions, and gil rewards.

Files:
* `leve_tracker.py` — CLI with `add`, `list`, `status`, and `export` commands.
  Stores data in a local JSON file (`leve_data.json` by default, overridable
  via `LEVE_DATA_FILE`). Allowances use a 4-per-12-hours rolling window.
* `tests/test_leve_tracker.py` — 11 pytest tests covering allowance math
  (usage, remaining, floor at zero, 12-hour window boundary, next refresh,
  gil totals, ordering, persistence, CSV export, timestamp parsing).
* `README.md` — purpose, usage with copy-paste commands, test command,
  license, credit to Asdale Dynamics, LLC.
* `LICENSE` — MIT License, copyright line exactly
  `Copyright (c) 2026 Asdale Dynamics, LLC`.
* `idea.md` — Step 0 quality-gate idea record with VERDICT: BUILD.
* `STATUS.md` — this file.

## How to run it

```bash
python3 leve_tracker.py add --class Carpenter --quest "Leather Strap" --gil 12500
python3 leve_tracker.py status
python3 leve_tracker.py list
python3 leve_tracker.py export --file leves.csv
```

Run the offline test suite:

```bash
python3 -m pytest
```

## Verification results

* `python3 -m pytest`: 11 passed.
* Manual CLI exercise (`add` x2, `status`, `list`, `export`): all commands
  ran successfully and produced correct output; CSV written with header and
  data rows.
* `py_compile` on both Python modules: OK.
* Python 3.13.5, pytest 9.1.1.

## Known gaps

* The allowance model is a shared pool of 4 per 12 hours across all classes;
  FFXIV's actual refresh behavior may differ per player — results should be
  treated as a personal log, not an authoritative game state.
* No per-class allowance breakdown in `status`.
* No undo/reset command; edit `leve_data.json` directly to correct entries.
* Timestamps are ISO-8601 UTC; `--at` accepts ISO-8601 strings only.
* Fan project: not affiliated with or endorsed by Square Enix; no game assets
  included.
