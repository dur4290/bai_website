#!/usr/bin/env python3
"""Inspect or rotate a BAI member API key without printing the secret value."""

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
from lab_feed_db import LabFeedDB  # noqa: E402
import auth  # noqa: E402


DB_PATH = os.environ.get(
    "LAB_FEED_DB",
    os.path.join(os.path.dirname(__file__), "..", "backend", "lab-feed.db"),
)


def build_parser():
    parser = argparse.ArgumentParser(description="Manage BAI member API keys.")
    parser.add_argument("--name", required=True, help="Member name.")
    parser.add_argument("--db", default=DB_PATH, help="SQLite DB path. Defaults to LAB_FEED_DB or backend/lab-feed.db.")
    parser.add_argument("--status", action="store_true", help="Show member status without exposing the API key.")
    parser.add_argument("--rotate", action="store_true", help="Generate and save a new API key for the member.")
    parser.add_argument("--out", help="File path where a rotated API key will be written.")
    parser.add_argument("--force", action="store_true", help="Overwrite --out if it already exists.")
    return parser


def write_secret(path: Path, api_key: str, force: bool) -> None:
    path = path.expanduser()
    if path.exists() and not force:
        raise SystemExit(f"Refusing to overwrite existing output file: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(api_key + "\n", encoding="utf-8")


def main() -> int:
    args = build_parser().parse_args()
    if args.rotate and not args.out:
        raise SystemExit("--rotate requires --out so the API key is not printed to the terminal.")

    db = LabFeedDB(args.db)
    db.init_schema()
    member = db.get_member_by_name_any_status(args.name)
    if not member:
        raise SystemExit(f"Member not found: {args.name}")

    print(f"Member: id={member['id']} name={member['name']} role={member['role']} status={member['status']}")
    if args.status or not args.rotate:
        print("API key: present (secret value hidden)")

    if args.rotate:
        api_key = auth.make_api_key()
        db.update_member_api_key(member["id"], api_key)
        out_path = Path(args.out)
        write_secret(out_path, api_key, args.force)
        print(f"API key rotated. New key was written to: {out_path.expanduser()}")
        print("Do not commit or paste this file into chat. Deliver it to the member through a secure channel.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
