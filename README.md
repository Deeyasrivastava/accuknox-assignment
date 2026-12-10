# AccuKnox assignment 1

    pip install -r requirements.txt

## 1. Books API to SQLite
    cd 1_books_api && python books.py --query "computer security"

## 2. Student scores
    cd 2_student_scores
    python -m http.server 8000      # terminal 1
    python scores.py                # terminal 2

## 3. CSV import
    cd 3_csv_import && python import_users.py users.csv

## Assumptions
- Books come from the Open Library search API; "publication year" is the first publish year.
- No scores API was given, so a local HTTP server serves scores.json. Names and scores are sample data.
- Valid scores are 0 to 100.
- Emails are unique and case-insensitive. The first occurrence wins.
