from datetime import date
from zoneinfo import ZoneInfo
import sqlite3
from pathlib import Path

DB_PATH = Path("mf.db")
IST = ZoneInfo("Asia/Kolkata")

def main():
    if not DB_PATH.exists():
        raise SystemExit("mf.db was not found.")

    today = date.today()
    # GitHub runners use UTC; derive the business date in India.
    from datetime import datetime
    today = datetime.now(IST).date()
    month_start = today.replace(day=1).isoformat()

    conn = sqlite3.connect(DB_PATH)
    try:
        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise SystemExit(f"SQLite integrity check failed: {integrity}")

        count_before = conn.execute("SELECT COUNT(*) FROM nav_history").fetchone()[0]
        conn.execute("DELETE FROM nav_history WHERE nav_date < ?", (month_start,))
        deleted = conn.execute("SELECT changes()").fetchone()[0]
        count_after = conn.execute("SELECT COUNT(*) FROM nav_history").fetchone()[0]

        if count_after == 0:
            raise SystemExit(
                "No NAV rows remain for the current month. Refusing to publish mf.db."
            )

        conn.commit()
        integrity_after = conn.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity_after != "ok":
            raise SystemExit(f"Post-cleanup SQLite integrity check failed: {integrity_after}")

        print(f"India date: {today.isoformat()}")
        print(f"Keeping NAV records from: {month_start}")
        print(f"Rows before cleanup: {count_before}")
        print(f"Rows removed from earlier months: {deleted}")
        print(f"Rows retained: {count_after}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
