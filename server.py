import csv
from datetime import date
from pathlib import Path

import duckdb
from fastmcp import FastMCP

mcp = FastMCP("DataAnalyzer")
CSV_PATH = Path(__file__).parent / "sample_data" / "transactions.csv"
SOURCE_COLUMNS = ["transaction_date", "merchant", "is_disputed"]

SQL = """
SELECT merchant, COUNT(*) AS disputed_transactions
FROM transactions
WHERE transaction_date >= ? AND transaction_date < ?
  AND is_disputed = TRUE
GROUP BY merchant
ORDER BY disputed_transactions DESC, merchant
""".strip()


@mcp.tool
def inspect_schema() -> dict:
    """List the column names in the sample transactions CSV."""
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as source:
        columns = csv.DictReader(source).fieldnames or []
    return {"source": CSV_PATH.name, "columns": columns}


@mcp.tool
def count_disputes_by_merchant(start_date: str, end_date: str) -> dict:
    """Count disputed transactions by merchant for [start_date, end_date)."""
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)
    if start >= end:
        raise ValueError("start_date must be before end_date.")

    transactions = []
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        missing = sorted(set(SOURCE_COLUMNS) - set(reader.fieldnames or []))
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")

        for row in reader:
            disputed = (row["is_disputed"] or "").strip().lower()
            if disputed not in {"true", "false"}:
                raise ValueError(f"Invalid is_disputed value on CSV line {reader.line_num}.")
            transactions.append(
                (date.fromisoformat(row["transaction_date"]), row["merchant"], disputed == "true")
            )

    with duckdb.connect() as connection:
        connection.execute("""
            CREATE TABLE transactions (
                transaction_date DATE,
                merchant VARCHAR,
                is_disputed BOOLEAN
            )
        """)
        if transactions:
            connection.executemany("INSERT INTO transactions VALUES (?, ?, ?)", transactions)
        rows = connection.execute(SQL, [start, end]).fetchall()

    return {
        "rows": [
            {"merchant": merchant, "disputed_transactions": count}
            for merchant, count in rows
        ],
        "source": CSV_PATH.name,
        "source_columns": SOURCE_COLUMNS,
        "sql": SQL,
        "parameters": [start.isoformat(), end.isoformat()],
    }


if __name__ == "__main__":
    mcp.run()
