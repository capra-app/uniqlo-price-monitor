"""Send one notification with every monitor's alerts, grouped by store."""
import glob
import json
import os
import sys

from monitor import chunk_lines, send_notification

STORE_ORDER = ("Uniqlo", "Arc'teryx", "IKEA", "Sierra")


def build_lines(paths, failed_run_url=""):
    by_store = {}
    for path in paths:
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                entry = json.loads(line)
                by_store.setdefault(entry["store"], []).extend(
                    entry["content"].splitlines()
                )

    lines = []
    for store in sorted(
        by_store,
        key=lambda name: STORE_ORDER.index(name) if name in STORE_ORDER else len(STORE_ORDER),
    ):
        if lines:
            lines.append("")
        lines.append(f"**{store}**")
        lines.extend(by_store[store])

    if failed_run_url:
        if lines:
            lines.append("")
        lines.append(f"A monitor job failed: {failed_run_url}")
    return lines


def main():
    paths = sorted(glob.glob(sys.argv[1] if len(sys.argv) > 1 else "digest-*.jsonl"))
    lines = build_lines(paths, os.getenv("FAILED_RUN_URL", ""))
    if not lines:
        print("Nothing to send.", flush=True)
        return
    # Discord caps message length, so a very large digest is split.
    for content in chunk_lines(lines):
        send_notification(content)


if __name__ == "__main__":
    main()
