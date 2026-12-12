# STATUS

## What was built

A small, local-first Python CLI for nurse preceptors and nurse educators to
track new-nurse competency sign-offs (IV starts, medication passes, patient
assessments) with dates, local JSON storage, and CSV export.

Files:
- `idea.md` — product idea, verdict VERDICT: BUILD
- `models.py` — `SignOffEntry` data model with validation (dates, skills,
  nurse name) and sign-off marking logic
- `storage.py` — local JSON read/write storage (`signoffs.json` by default)
- `nurse_preceptor_cli.py` — argparse CLI: `init`, `add`, `list`, `sign-off`,
  `export`
- `tests/test_signoffs.py` — pytest suite covering validation, entry creation,
  sign-off marking, storage round-trip, CSV export, and edge cases (20 tests)
- `README.md` — usage instructions with copy-paste commands, credits
  Asdale Dynamics, LLC
- `LICENSE` — MIT License, Copyright (c) 2026 Asdale Dynamics, LLC
- `.gitignore` — ignores `__pycache__`, `*.pyc`, `signoffs.json`, `.pytest_cache/`
- `STATUS.md` — this file

## How to run

Requires Python 3 (tested with 3.13.5). No external packages.

```bash
python3 nurse_preceptor_cli.py init
python3 nurse_preceptor_cli.py add --nurse "Jane Doe" --skill "IV start" --date 2026-01-10 --preceptor "Preceptor One"
python3 nurse_preceptor_cli.py list
python3 nurse_preceptor_cli.py sign-off --id <entry-id>
python3 nurse_preceptor_cli.py export --csv signoffs-export.csv
```

Use `--log <path>` before the subcommand to choose a different JSON log file.

## Verification results

- `python3 -m pytest`: 20 passed, 0 failed (runs offline, no network)
- CLI exercised end-to-end: init, add (3 entries across 2 nurses), list,
  sign-off, CSV export all produced correct output
- Error handling verified: invalid skill and date rejected, double sign-off
  rejected, unknown entry id rejected with exit code 1, ambiguous id prefix
  rejected with guidance
- Corrupt/non-list JSON files raise ValueError on load
- `from_dict` handles missing keys with safe defaults
- No secrets, API keys, or personal data in files

## Known gaps

- Entry lookup by id prefers exact match, then falls back to prefix matching;
  ambiguous prefixes are rejected with guidance
- No editing or deletion of existing entries (scope kept small per quality
  gate)
- Single-user local file; no concurrent-write locking

## Credits

Built by Asdale Dynamics, LLC (Dylan Asdale, Indiana). Education only — not
medical advice.
