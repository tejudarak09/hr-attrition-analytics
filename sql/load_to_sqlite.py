"""
Load the raw CSV into a local SQLite database and run sanity checks.

Run from the project folder (Windows or any OS, no Docker, no installs
beyond Python's standard library):
    python sql/load_to_sqlite.py

Creates outputs/hr_attrition.db with one table: employees
Then run the queries in sql/queries.sql against that database, e.g. with
DB Browser for SQLite, or:
    python -c "import sqlite3; print(sqlite3.connect('outputs/hr_attrition.db').execute('SELECT COUNT(*) FROM employees').fetchone())"
"""

import csv
import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CSV_FILE = BASE / "data" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
DB_FILE = BASE / "outputs" / "hr_attrition.db"


def main() -> None:
    DB_FILE.parent.mkdir(exist_ok=True)
    with CSV_FILE.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames
        rows = list(reader)
    if not columns:
        raise ValueError("CSV has no header row")

    # Infer a simple type per column: INTEGER/REAL if every value parses, else TEXT.
    def column_type(col: str) -> str:
        for row in rows:
            value = row[col]
            try:
                int(value)
                continue
            except ValueError:
                pass
            try:
                float(value)
                return "REAL"
            except ValueError:
                return "TEXT"
        return "INTEGER"

    definitions = ", ".join(f'"{col}" {column_type(col)}' for col in columns)
    placeholders = ", ".join("?" for _ in columns)

    if DB_FILE.exists():
        DB_FILE.unlink()  # rebuild cleanly every run
    conn = sqlite3.connect(DB_FILE)
    try:
        conn.execute(f"CREATE TABLE employees ({definitions})")
        conn.executemany(
            f"INSERT INTO employees VALUES ({placeholders})",
            [[row[col] for col in columns] for row in rows],
        )
        conn.commit()

        total, leavers = conn.execute(
            "SELECT COUNT(*), SUM(Attrition = 'Yes') FROM employees"
        ).fetchone()
        rate = round(100 * leavers / total, 2)
        print(f"Loaded {total} rows into {DB_FILE}")
        print(f"Check: leavers={leavers}, overall attrition rate={rate}%")
        assert total == len(rows), "Row count in SQLite does not match the CSV"
        print("Check passed: SQLite row count matches the CSV.")
        print("Next: run the queries in sql/queries.sql against outputs/hr_attrition.db")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
