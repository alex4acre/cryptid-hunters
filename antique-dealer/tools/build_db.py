"""Builds sales.db, which the game reads, from prices.csv.

    python3 tools/build_db.py

Every price comes from the page in its source column. Don't put guesses in here.
"""
import csv
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SITE = "https://underpricedai.com/"
COLLECTED = "2026-12-28"
KINDS = {"antique", "vintage", "lookalike"}


def rows():
    with open(HERE / "prices.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="|", quoting=csv.QUOTE_NONE):
            low, median, high = (float(row[k]) for k in ("low", "median", "high"))
            if not 0 < low <= median <= high or row["kind"] not in KINDS or not row["source"]:
                raise SystemExit(f"Check this row: {row['name']}")
            slug = row["source"]
            url = SITE + ("blog/" + slug[5:] if slug.startswith("blog:") else "worth/" + slug)
            yield (row["name"], row["picture"], row["kind"], int(row["heavy"]), low, median, high,
                   int(row["sales"]) if row["sales"] else None, row["note"], row["claim"], row["clue"],
                   url, COLLECTED)


def main():
    path = HERE / "sales.db"
    path.unlink(missing_ok=True)
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE sold (
        id INTEGER PRIMARY KEY, name TEXT UNIQUE, picture TEXT, kind TEXT, heavy INTEGER,
        low REAL, median REAL, high REAL, sales INTEGER, note TEXT, claim TEXT, clue TEXT,
        source TEXT, collected TEXT)""")
    data = list(rows())
    db.executemany("INSERT INTO sold VALUES (NULL,?,?,?,?,?,?,?,?,?,?,?,?,?)", data)
    db.commit()
    db.close()
    print(f"{len(data)} kinds of items, from {sum(r[7] or 0 for r in data)} sales")


if __name__ == "__main__":
    main()
