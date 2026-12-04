# FFXIV Levequest Tracker CLI

A small, local-first Python command-line tool for FFXIV players who want to
track levequest allowances, completions, and gil rewards without leaving the
command line.

Data is stored in a local JSON file (`leve_data.json` by default). Nothing is
sent over the network, no account is required, and no game assets are used.
This is a fan project and is not affiliated with or endorsed by Square Enix.

## Who this is for

FFXIV crafters and gatherers who turn levequests into gil and want a simple,
offline record of:

* how many leve allowances are left in the current 12-hour window,
* when the next allowance refreshes,
* which leves were completed, for which class, and for how much gil,
* a CSV export for personal bookkeeping.

## Usage

Clone or copy this folder, then run the CLI with Python 3:

```bash
python3 leve_tracker.py add --class Carpenter --quest "Leather Strap" --gil 12500
python3 leve_tracker.py add --class Botanist --quest "Fresh from the Fields" --gil 8200
python3 leve_tracker.py status
python3 leve_tracker.py list
python3 leve_tracker.py export --file leves.csv
```

Commands:

* `add` — record a completed levequest. Requires `--class`, `--quest`, and
  `--gil`. Optionally pass `--at` with an ISO-8601 timestamp; otherwise the
  completion is logged at the current time.
* `list` — show all recorded completions, newest first.
* `status` — show allowances used, allowances remaining, and the next refresh
  time. Optionally pass `--at` to check the state at a reference time.
* `export` — write all completions to a CSV file with `--file`.

Example output:

```
$ python3 leve_tracker.py status
Allowances used: 2/4
Allowances remaining: 2
Next refresh: 2026-12-04 18:00 UTC
```

Storage location defaults to `leve_data.json` in the current folder. Override
it with the `LEVE_DATA_FILE` environment variable if needed.

## Running the tests

Tests are written with pytest and run entirely offline:

```bash
python3 -m pytest
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

## Credit

Built and published by Asdale Dynamics, LLC (Indiana, formed October 2026),
founded by Dylan Asdale — registered nurse turned AI author and author of
_The Massive AI Manual_. Asdale Dynamics focuses on beginner-friendly AI
education, practical open-source tools, and small-business helpers. Learn more
at dylanasdale.github.io.

This is a fan project for the FFXIV community. No game assets are included or
distributed.
