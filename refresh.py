#!/usr/bin/env python3
"""Publish the latest generated summaries to the static GitHub Pages site.

Reads the newest stored summary per locale straight from the AI-worker's SQLite
store (no running HTTP server required -- the daily scheduler is what fills it),
writes them as static JSON next to index.html, then commits and pushes so
GitHub Pages serves the fresh content.

Run this once a day (after the scheduler has generated the day's content):

    cd site && python refresh.py

That's the entire "publish tomorrow's learning" step -- generation already
happened on the server; this just copies the result into the public site.
"""
from __future__ import annotations

import json
import pathlib
import sqlite3
import subprocess
import sys

SITE_DIR = pathlib.Path(__file__).resolve().parent
DB_PATH = SITE_DIR.parent / "apps" / "ai-worker" / "data" / "summaries.db"
LOCALES = ("en", "he")


def latest_payload(conn: sqlite3.Connection, locale: str) -> dict | None:
    row = conn.execute(
        "SELECT payload FROM summaries WHERE locale = ? ORDER BY date DESC, created_at DESC LIMIT 1",
        (locale,),
    ).fetchone()
    return json.loads(row[0]) if row else None


def main() -> int:
    if not DB_PATH.exists():
        print(f"! summaries DB not found at {DB_PATH}\n  Start the AI worker so the daily scheduler can generate content first.")
        return 1

    (SITE_DIR / "data").mkdir(exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    dates = set()
    for locale in LOCALES:
        payload = latest_payload(conn, locale)
        if payload is None:
            print(f"! no stored summary for locale={locale} yet -- skipping")
            continue
        out = SITE_DIR / "data" / f"{locale}.json"
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        dates.add(payload.get("date", "?"))
        print(f"  wrote {out.relative_to(SITE_DIR)}  (date={payload.get('date')})")
    conn.close()

    # commit + push so GitHub Pages picks up the new content
    label = ", ".join(sorted(dates)) or "update"
    subprocess.run(["git", "add", "data"], cwd=SITE_DIR, check=True)
    commit = subprocess.run(
        ["git", "commit", "-m", f"Daily summaries: {label}"], cwd=SITE_DIR
    )
    if commit.returncode != 0:
        print("  (nothing changed since last publish)")
        return 0
    subprocess.run(["git", "push"], cwd=SITE_DIR, check=True)
    print("  pushed -- GitHub Pages will update in ~1 minute.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
