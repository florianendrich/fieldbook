"""Daily database backup: online snapshot + retention (default 30 days).

Uses SQLite's online backup API, which is safe against a live WAL-mode database.
Run as the `fieldbook` user so both source and destination keep the right ownership.
"""

import argparse
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path


def backup(source: str, dest_dir: str, keep_days: int = 30) -> Path:
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y-%m-%d")
    dest = dest_dir / f"fieldbook-{stamp}.db"

    src = sqlite3.connect(source)
    try:
        dst = sqlite3.connect(dest)
        try:
            src.backup(dst)
        finally:
            dst.close()
    finally:
        src.close()

    cutoff = datetime.now() - timedelta(days=keep_days)
    for old in dest_dir.glob("fieldbook-*.db"):
        try:
            date = datetime.strptime(old.stem.removeprefix("fieldbook-"), "%Y-%m-%d")
        except ValueError:
            continue
        if date < cutoff:
            old.unlink()

    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--dest-dir", required=True)
    parser.add_argument("--keep-days", type=int, default=30)
    args = parser.parse_args()
    print(backup(args.source, args.dest_dir, args.keep_days))
