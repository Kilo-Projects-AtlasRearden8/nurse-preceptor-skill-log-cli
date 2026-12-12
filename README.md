# Nurse Preceptor Sign-Off Log CLI

A small, local-first Python CLI for nurse preceptors and nurse educators to track
new-nurse competency sign-offs — IV starts, medication passes, and patient
assessments — with dates, local JSON storage, and CSV export.

Built as an education-only healthcare-worker aid by **Asdale Dynamics, LLC**
(Indiana, formed Oct 2026). No medical advice, no API keys, no cloud
dependency. Your data stays in a JSON file on your machine.

## Why this exists

New nurses completing orientation need dated competency sign-offs from a
preceptor. Paper sign-off sheets get lost on the unit, which delays proof of
competency and the nurse's ability to practice independently. This CLI keeps
every sign-off dated, searchable, and exportable to CSV for manager review.

## Usage

Run from this folder. Python 3.10+ is required; no external packages are needed.

### 1. Initialize the log file

```bash
python nurse_preceptor_cli.py init
```

This creates `signoffs.json` in the current folder. To use a different file:

```bash
python nurse_preceptor_cli.py init --log /path/to/my-log.json
```

### 2. Add a sign-off

```bash
python nurse_preceptor_cli.py add --nurse "Jane Doe" --skill "IV start" --date 2026-01-10 --preceptor "Preceptor One" --notes "First supervised IV start"
```

Valid skills: `IV start`, `medication pass`, `assessment`. Dates use `YYYY-MM-DD`.

### 3. List sign-offs

```bash
python nurse_preceptor_cli.py list
```

Filter by nurse:

```bash
python nurse_preceptor_cli.py list --nurse "Jane Doe"
```

### 4. Mark a sign-off as complete

Find the entry id with `list`, then:

```bash
python nurse_preceptor_cli.py sign-off --id <entry-id>
```

Optionally supply the sign-off date:

```bash
python nurse_preceptor_cli.py sign-off --id <entry-id> --date 2026-01-12
```

### 5. Export to CSV

```bash
python nurse_preceptor_cli.py export --csv signoffs-export.csv
```

## Running tests

Tests use pytest and run entirely offline:

```bash
python -m pytest
```

## Project files

- `nurse_preceptor_cli.py` — command-line interface
- `models.py` — sign-off data model and validation
- `storage.py` — local JSON read/write storage
- `tests/test_signoffs.py` — pytest suite for sign-off logic
- `LICENSE` — MIT License, Copyright (c) 2026 Asdale Dynamics, LLC
- `idea.md` — product idea and verdict
- `STATUS.md` — build notes and verification results

## Credit

Built and published by **Asdale Dynamics, LLC** (Dylan Asdale, registered nurse
and AI author, Indiana). Part of the LLC's line of small practical tools and
beginner-friendly AI/tech guides.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.
