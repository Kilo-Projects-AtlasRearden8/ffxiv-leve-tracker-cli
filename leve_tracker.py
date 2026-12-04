"""FFXIV levequest allowance tracker.

Local-first command-line tool for FFXIV players tracking levequest
allowances, completions, and gil rewards. Data is stored in a local JSON
file; nothing is sent over the network. Fan project, no game assets.
"""

import argparse
import csv
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from uuid import uuid4

ALLOWANCES_PER_WINDOW = 4
WINDOW_HOURS = 12
DEFAULT_DATA_FILE = "leve_data.json"


def parse_timestamp(value):
    """Parse an ISO-8601 timestamp, returning an aware UTC datetime."""
    if value is None:
        return datetime.now(timezone.utc)
    if isinstance(value, datetime):
        dt = value
    else:
        dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


class LeveTracker:
    """Track levequest completions and compute allowance state."""

    def __init__(self, data_file=DEFAULT_DATA_FILE):
        self.data_file = data_file
        self.data = self._load()

    def _load(self):
        if not os.path.exists(self.data_file):
            return {"completions": []}
        try:
            with open(self.data_file, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, json.JSONDecodeError):
            return {"completions": []}
        if not isinstance(data, dict):
            return {"completions": []}
        data.setdefault("completions", [])
        if not isinstance(data["completions"], list):
            data["completions"] = []
        return data

    def save(self):
        with open(self.data_file, "w", encoding="utf-8") as handle:
            json.dump(self.data, handle, indent=2)

    def add_completion(self, leve_class, quest, gil, completed_at=None):
        """Record a completed levequest, consuming one allowance."""
        entry = {
            "id": str(uuid4()),
            "class": leve_class,
            "quest": quest,
            "gil": int(gil),
            "completed_at": parse_timestamp(completed_at).isoformat(),
        }
        self.data["completions"].append(entry)
        self.save()
        return entry

    def completions(self):
        """All completions, newest first."""
        return sorted(
            self.data["completions"],
            key=lambda entry: entry["completed_at"],
            reverse=True,
        )

    def recent_completions(self, now=None):
        """Completions inside the current 12-hour allowance window."""
        now = parse_timestamp(now)
        window_start = now - timedelta(hours=WINDOW_HOURS)
        return [
            entry
            for entry in self.data["completions"]
            if parse_timestamp(entry["completed_at"]) >= window_start
        ]

    def allowances_used(self, now=None):
        return len(self.recent_completions(now))

    def allowances_remaining(self, now=None):
        return max(0, ALLOWANCES_PER_WINDOW - self.allowances_used(now))

    def next_refresh(self, now=None):
        """Earliest time an allowance returns, or None if fully charged."""
        now = parse_timestamp(now)
        recent = self.recent_completions(now)
        if not recent:
            return None
        return min(
            parse_timestamp(entry["completed_at"]) + timedelta(hours=WINDOW_HOURS)
            for entry in recent
        )

    def total_gil(self):
        return sum(int(entry.get("gil", 0)) for entry in self.data["completions"])

    def classes(self):
        return sorted({entry.get("class", "") for entry in self.data["completions"]})

    def export_csv(self, path):
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["id", "class", "quest", "gil", "completed_at"])
            for entry in self.completions():
                writer.writerow(
                    [
                        entry.get("id", ""),
                        entry.get("class", ""),
                        entry.get("quest", ""),
                        entry.get("gil", ""),
                        entry.get("completed_at", ""),
                    ]
                )


def format_timestamp(value):
    dt = parse_timestamp(value)
    return dt.strftime("%Y-%m-%d %H:%M UTC")


def build_parser():
    parser = argparse.ArgumentParser(
        description="Track FFXIV levequest allowances, completions, and gil locally."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Record a completed levequest.")
    add.add_argument("--class", dest="leve_class", required=True, help="Class or job (e.g. Carpenter).")
    add.add_argument("--quest", required=True, help="Levequest name.")
    add.add_argument("--gil", required=True, type=int, help="Gil reward.")
    add.add_argument("--at", help="Completion time (ISO-8601). Defaults to now.")

    sub.add_parser("list", help="List recorded completions.")

    status = sub.add_parser("status", help="Show allowance state.")
    status.add_argument("--at", help="Reference time (ISO-8601). Defaults to now.")

    export = sub.add_parser("export", help="Export completions to CSV.")
    export.add_argument("--file", required=True, help="Output CSV path.")

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    tracker = LeveTracker()

    if args.command == "add":
        tracker.add_completion(args.leve_class, args.quest, args.gil, args.at)
        print(f"Logged {args.gil} gil for {args.quest} ({args.leve_class}).")
    elif args.command == "list":
        entries = tracker.completions()
        if not entries:
            print("No completions recorded yet.")
            return 0
        for entry in entries:
            print(
                f"{format_timestamp(entry['completed_at'])}  "
                f"{entry['class']:<14} {entry['quest']:<30} {entry['gil']:>6} gil"
            )
    elif args.command == "status":
        used = tracker.allowances_used(args.at)
        remaining = tracker.allowances_remaining(args.at)
        refresh = tracker.next_refresh(args.at)
        print(f"Allowances used: {used}/{ALLOWANCES_PER_WINDOW}")
        print(f"Allowances remaining: {remaining}")
        if refresh is None:
            print("Next refresh: fully charged")
        else:
            print(f"Next refresh: {format_timestamp(refresh)}")
    elif args.command == "export":
        tracker.export_csv(args.file)
        print(f"Exported {len(tracker.completions())} completions to {args.file}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
