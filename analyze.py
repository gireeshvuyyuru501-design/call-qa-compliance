import csv
from datetime import date
from pathlib import Path

import duckdb

csv_path = Path(__file__).parent / "sample_data" / "transactions.csv"
expected_header = ["transaction_id", "transaction_date", "merchant", "is_disputed"]

transactions = []
with csv_path.open(encoding="utf-8-sig", newline="") as source:
    reader = csv.reader(source, strict=True)
    if next(reader, None) != expected_header:
        raise SystemExit("Unexpected CSV header. Check the first line of transactions.csv.")

    for row in reader:
        if not row:
            continue
        if len(row) != 4 or row[3].strip().lower() not in {"true", "false"}:
            raise SystemExit(f"Invalid CSV row on line {reader.line_num}: {row!r}")
        transaction_id, date_text, merchant, disputed = row
        try:
            transaction_date = date.fromisoformat(date_text.strip())
        except ValueError:
            raise SystemExit(f"Invalid date on CSV line {reader.line_num}: {date_text!r}")
        transactions.append(
            (transaction_id, transaction_date, merchant, disputed.strip().lower() == "true")
        )

if not transactions:
    raise SystemExit("The CSV contains no transactions.")

with duckdb.connect() as connection:
    connection.execute("""
        CREATE TABLE transactions (
            transaction_id VARCHAR,
            transaction_date DATE,
            merchant VARCHAR,
            is_disputed BOOLEAN
        )
    """)
    connection.executemany("INSERT INTO transactions VALUES (?, ?, ?, ?)", transactions)
    rows = connection.execute("""
        SELECT merchant, COUNT(*) AS disputed_transactions
        FROM transactions
        WHERE transaction_date >= ? AND transaction_date < ?
          AND is_disputed = TRUE
        GROUP BY merchant
        ORDER BY disputed_transactions DESC, merchant
    """, [date(2026, 11, 1), date(2026, 12, 1)]).fetchall()

for merchant, count in rows:
    print(f"{merchant} | {count}")
