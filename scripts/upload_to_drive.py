import base64
import json
import os
import sys
from pathlib import Path

import requests

DB_PATH = Path("mf.db")

def main():
    endpoint = os.environ.get("AMFI_DRIVE_UPLOAD_URL", "").strip()
    token = os.environ.get("AMFI_DRIVE_UPLOAD_TOKEN", "").strip()

    if not endpoint or not token:
        raise SystemExit(
            "Google Drive upload cannot run: configure AMFI_DRIVE_UPLOAD_URL "
            "and AMFI_DRIVE_UPLOAD_TOKEN in GitHub Actions secrets."
        )

    if not DB_PATH.exists():
        raise SystemExit("mf.db was not found.")

    raw = DB_PATH.read_bytes()
    if len(raw) < 100:
        raise SystemExit("mf.db is unexpectedly small; refusing to upload.")

    import sqlite3
    conn = sqlite3.connect(DB_PATH)
    try:
        result = conn.execute("PRAGMA integrity_check").fetchone()[0]
        if result != "ok":
            raise SystemExit(f"SQLite integrity check failed before upload: {result}")
    finally:
        conn.close()

    payload = {
        "action": "upload",
        "token": token,
        "filename": "mf.db",
        "contentBase64": base64.b64encode(raw).decode("ascii"),
    }

    response = requests.post(
        endpoint,
        data=json.dumps(payload),
        headers={"Content-Type": "application/json"},
        timeout=180,
    )
    response.raise_for_status()

    try:
        result = response.json()
    except ValueError:
        raise SystemExit(f"Apps Script returned an unreadable response: {response.text[:500]}")

    if not result.get("ok"):
        raise SystemExit(f"Google Drive upload failed: {result.get('error', 'Unknown error')}")

    if int(result.get("sizeBytes", -1)) != len(raw):
        raise SystemExit(
            f"Drive size verification failed: local={len(raw)}, "
            f"Drive={result.get('sizeBytes')}"
        )

    print("Google Drive upload successful.")
    print(f"Drive file ID: {result.get('fileId')}")
    print(f"Uploaded size: {len(raw):,} bytes")

if __name__ == "__main__":
    main()
