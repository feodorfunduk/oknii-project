import csv
import os


def load_sales_data(filepath):
    records = []
    with open(filepath, mode="r", encoding="utf-8", newline="") as f:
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
                    "month": int(row["Date"].strip().split("/")[0]),
                    "time": row["Time"],
                    "payment": row["Payment"],
                    "cogs": float(row["Cost of goods sold"]),
                    "gross_income": float(row["Gross income"]),
                    "rating": float(row["Customer stratification rating"]),
                }
            )
    return records


if __name__ == "__main__":
    if not os.path.exists("data/source.csv"):
        os.chdir("..")
    rows = load_sales_data("data/source.csv")
    print(f"Loaded {len(rows)} rows")
