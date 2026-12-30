#!/bin/sh
# Read-only query and status count for the caller's local synthetic fixtures.
set -eu
log=${1:-qa-local.log}
db=${2:-qa-local.sqlite3}
if [ ! -f "$log" ] || [ ! -f "$db" ]; then echo "Run server and client first." >&2; exit 2; fi
printf '%s\n' '--- HTTP status counts ---'
grep -Eo 'status=[0-9]{3}' "$log" | sort | uniq -c
printf '%s\n' '--- client/server errors (if any) ---'
grep -E 'status=[45][0-9]{2}' "$log" || true
python - "$db" <<'PY'
import sqlite3,sys
from pathlib import Path
with sqlite3.connect(Path(sys.argv[1]).resolve().as_uri()+"?mode=ro",uri=True) as c:
    print("--- Foreign-key violations ---")
    print(c.execute("PRAGMA foreign_key_check").fetchall())
    print("--- Build / sessions / event count ---")
    for row in c.execute("""
    SELECT b.id, COUNT(DISTINCT s.id), COUNT(e.id)
    FROM builds b LEFT JOIN sessions s ON s.build_id=b.id
    LEFT JOIN events e ON e.session_id=s.id GROUP BY b.id ORDER BY b.id
    """): print(*row)
PY
