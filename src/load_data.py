import csv
from pathlib import Path


def parse_month(date_str):
    """Extract numeric month (1-12) from a M/D/YYYY date string."""
    month_part = date_str.strip().split("/")[0]
    return int(month_part)


def load_sales_data(filepath):
    """Read supermarket sales CSV and convert numeric columns to numbers."""
    path = Path(filepath)
    records = []
    with path.open(mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(
                {
                    "invoice_id": row["Invoice ID"],
                    "branch": row["Branch"],
                    "city": row["City"],
                    "customer_type": row["Customer type"],
                    "gender": row["Gender"],
                    "product_line": row["Product line"],
                    "unit_price": float(row["Unit price"]),
                    "quantity": int(row["Quantity"]),
                    "tax": float(row["Tax 5%"]),
                    "total": float(row["Total"]),
                    "date": row["Date"],
                    "month": parse_month(row["Date"]),
                    "time": row["Time"],
                    "payment": row["Payment"],
                    "cogs": float(row["Cost of goods sold"]),
                    "gross_income": float(row["Gross income"]),
                    "rating": float(row["Customer stratification rating"]),
                }
            )
    return records


if __name__ == "__main__":
    data_path = Path(__file__).resolve().parent.parent / "data" / "source.csv"
    rows = load_sales_data(data_path)
    print(f"Loaded {len(rows)} rows from {data_path.name}")
