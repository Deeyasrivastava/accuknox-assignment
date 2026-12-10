"""Fetch books from a REST API, store them in SQLite, print what was stored."""
import argparse
import sqlite3
import sys

import requests

API_URL = "https://openlibrary.org/search.json"


def fetch_books(query, limit):
    resp = requests.get(
        API_URL,
        params={"q": query, "limit": limit, "fields": "key,title,author_name,first_publish_year"},
        headers={"User-Agent": "books-assignment/1.0"},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json().get("docs", [])


def save_books(conn, docs):
    conn.execute(
        """CREATE TABLE IF NOT EXISTS books (
               api_key TEXT PRIMARY KEY,
               title   TEXT NOT NULL,
               author  TEXT,
               year    INTEGER
           )"""
    )
    rows = [
        (d["key"], d["title"], ", ".join(d.get("author_name", [])) or None, d.get("first_publish_year"))
        for d in docs
        if d.get("key") and d.get("title")
    ]
    with conn:  # one transaction: all rows or none
        conn.executemany(
            """INSERT INTO books VALUES (?, ?, ?, ?)
               ON CONFLICT(api_key) DO UPDATE SET
                   title = excluded.title, author = excluded.author, year = excluded.year""",
            rows,
        )
    return len(rows)


def show_books(conn):
    print(f"{'Year':<6}{'Title':<50}Author")
    for title, author, year in conn.execute("SELECT title, author, year FROM books ORDER BY year"):
        print(f"{year or '-':<6}{title[:48]:<50}{author or 'Unknown'}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", default="computer security")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--db", default="books.db")
    args = parser.parse_args()

    try:
        docs = fetch_books(args.query, args.limit)
    except (requests.RequestException, ValueError) as exc:
        sys.exit(f"API request failed: {exc}")

    conn = sqlite3.connect(args.db)
    print(f"Stored {save_books(conn, docs)} books\n")
    show_books(conn)
    conn.close()


if __name__ == "__main__":
    main()
