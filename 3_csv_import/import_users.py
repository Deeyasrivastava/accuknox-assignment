"""Import users (name, email) from a CSV file into SQLite."""
import argparse
import csv
import re
import sqlite3
import sys

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def import_users(csv_path, db_path):
    conn = sqlite3.connect(db_path)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS users (
               id    INTEGER PRIMARY KEY,
               name  TEXT NOT NULL,
               email TEXT NOT NULL UNIQUE
           )"""
    )
    inserted, rejected = 0, []
    # utf-8-sig strips the BOM that Excel adds to CSV exports
    with open(csv_path, newline="", encoding="utf-8-sig") as fh, conn:
        reader = csv.DictReader(fh)
        if not {"name", "email"} <= set(reader.fieldnames or []):
            raise ValueError("CSV needs 'name' and 'email' columns")
        for row in reader:
            name = (row["name"] or "").strip()
            email = (row["email"] or "").strip().lower()
            if not name or not EMAIL_RE.match(email):
                rejected.append((reader.line_num, "missing name or invalid email"))
                continue
            cur = conn.execute("INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", (name, email))
            if cur.rowcount:
                inserted += 1
            else:
                rejected.append((reader.line_num, "duplicate email"))
    conn.close()
    return inserted, rejected


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_file")
    parser.add_argument("--db", default="users.db")
    args = parser.parse_args()
    try:
        inserted, rejected = import_users(args.csv_file, args.db)
    except (OSError, ValueError, csv.Error) as exc:
        sys.exit(f"Import failed: {exc}")
    print(f"Inserted: {inserted}  Rejected: {len(rejected)}")
    for line, reason in rejected:
        print(f"  line {line}: {reason}")


if __name__ == "__main__":
    main()
