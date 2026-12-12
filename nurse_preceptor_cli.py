"""Command-line interface for tracking new-nurse competency sign-offs.

Local-first: all data lives in a JSON file in the current folder. No API keys,
no cloud dependency, education only.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from typing import List, Optional

from models import SignOffEntry, VALID_SKILLS, is_valid_date, is_valid_skill
from storage import DEFAULT_LOG_PATH, init_log, load_entries, save_entries


def _parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="nurse-preceptor-cli",
        description="Track dated competency sign-offs for new nurses (IV starts, "
        "medication passes, assessments) in a local JSON log.",
    )
    parser.add_argument(
        "--log",
        type=Path,
        default=DEFAULT_LOG_PATH,
        help="Path to the JSON sign-off log file (default: signoffs.json)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Create an empty sign-off log file")

    p_add = sub.add_parser("add", help="Add a new sign-off entry")
    p_add.add_argument("--nurse", required=True, help="New nurse's name")
    p_add.add_argument(
        "--skill",
        required=True,
        help=f"Competency skill: {', '.join(VALID_SKILLS)}",
    )
    p_add.add_argument("--date", required=True, help="Date performed (YYYY-MM-DD)")
    p_add.add_argument("--preceptor", default="", help="Preceptor name")
    p_add.add_argument("--notes", default="", help="Optional notes")

    p_list = sub.add_parser("list", help="List sign-off entries")
    p_list.add_argument("--nurse", default=None, help="Filter by nurse name")

    p_sign = sub.add_parser("sign-off", help="Mark an entry as signed off")
    p_sign.add_argument("--id", required=True, help="Entry id (from `list`)")
    p_sign.add_argument(
        "--date",
        default=None,
        help="Date signed off (YYYY-MM-DD; defaults to today)",
    )

    p_export = sub.add_parser("export", help="Export entries to CSV")
    p_export.add_argument("--csv", required=True, help="Output CSV file path")

    return parser.parse_args(argv)


def cmd_init(args: argparse.Namespace) -> int:
    init_log(args.log)
    print(f"Initialized sign-off log at {args.log}")
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    entries = load_entries(args.log)
    try:
        entry = SignOffEntry.create(
            nurse_name=args.nurse,
            skill=args.skill,
            date_performed=args.date,
            preceptor_name=args.preceptor,
            notes=args.notes,
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    entries.append(entry)
    save_entries(entries, args.log)
    print(f"Added sign-off for {entry.nurse_name} - {entry.skill} on {entry.date_performed}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    entries = load_entries(args.log)
    if args.nurse:
        entries = [e for e in entries if e.nurse_name.lower() == args.nurse.lower()]
    entries.sort(key=lambda e: (e.date_performed, e.nurse_name))
    if not entries:
        print("No sign-off entries found.")
        return 0
    print(f"{'ID':<8} {'Nurse':<20} {'Skill':<18} {'Date':<12} {'Signed':<7} {'Preceptor'}")
    print("-" * 80)
    for entry in entries:
        signed = "yes" if entry.signed_off else "no"
        print(
            f"{entry.id[:8]:<8} {entry.nurse_name:<20} {entry.skill:<18} "
            f"{entry.date_performed:<12} {signed:<7} {entry.preceptor_name}"
        )
    return 0


def cmd_sign_off(args: argparse.Namespace) -> int:
    entries = load_entries(args.log)
    exact = [e for e in entries if e.id == args.id]
    if len(exact) == 1:
        matches = exact
    else:
        matches = [e for e in entries if e.id.startswith(args.id)]
        if len(matches) > 1:
            print(
                f"Error: id prefix {args.id} matches {len(matches)} entries. "
                "Use a longer prefix or the full id.",
                file=sys.stderr,
            )
            return 1
    if not matches:
        print(f"Error: no entry found with id {args.id}", file=sys.stderr)
        return 1
    entry = matches[0]
    try:
        entry.mark_signed_off(args.date)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    save_entries(entries, args.log)
    print(
        f"Signed off {entry.nurse_name} - {entry.skill} on {entry.date_signed_off}"
    )
    return 0


def cmd_export(args: argparse.Namespace) -> int:
    entries = load_entries(args.log)
    entries.sort(key=lambda e: (e.date_performed, e.nurse_name))
    output = Path(args.csv)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "id",
                "nurse_name",
                "skill",
                "date_performed",
                "signed_off",
                "date_signed_off",
                "preceptor_name",
                "notes",
            ]
        )
        for entry in entries:
            writer.writerow(
                [
                    entry.id,
                    entry.nurse_name,
                    entry.skill,
                    entry.date_performed,
                    entry.signed_off,
                    entry.date_signed_off or "",
                    entry.preceptor_name,
                    entry.notes,
                ]
            )
    print(f"Exported {len(entries)} entries to {output}")
    return 0


COMMANDS = {
    "init": cmd_init,
    "add": cmd_add,
    "list": cmd_list,
    "sign-off": cmd_sign_off,
    "export": cmd_export,
}


def main(argv: Optional[List[str]] = None) -> int:
    args = _parse_args(argv)
    return COMMANDS[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
