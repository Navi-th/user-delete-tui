"""
audit.py — writes every delete action to audit.log as JSON lines.
"""

import json
from datetime import datetime
from pathlib import Path

AUDIT_FILE = Path("audit.log")


def write(
    kind: str,          # "rows" | "whole_table"
    table: str,
    user_id: str,
    deleted_ids: list,
    count: int,
) -> None:
    entry = {
        "ts":          datetime.now().isoformat(),
        "kind":        kind,
        "table":       table,
        "user_id":     user_id,
        "deleted_ids": deleted_ids,
        "count":       count,
    }
    with open(AUDIT_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")
