from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

try:
    from load_data import load_sales_data
except ImportError:
    from src.load_data import load_sales_data


MONTH_NAMES = {
    1: "Январь",
    2: "Февраль",
    3: "Март",
}


def count_rows(rows):
    """Return the total number of records loaded from the CSV file."""
    return len(rows)


def sum_field(rows, field):
    """Calculate the sum of a numeric field across all rows."""
    total = 0.0
    for row in rows:
        total += row[field]
    return total


def average_field(rows, field):
    """Calculate the arithmetic mean of a numeric field."""
    if not rows:
        return 0.0
    return sum_field(rows, field) / len(rows)


def sum_by_group(rows, group_field, value_field):
    """Aggregate a numeric field grouped by a categorical field."""
    totals = {}
    for row in rows:
        key = row[group_field]
        totals[key] = totals.get(key, 0.0) + row[value_field]
    return totals


def top_group(totals):
    """Return (name, value) for the group with the largest total."""
    best_name = None
    best_value = None
    for name, value in totals.items():
        if best_value is None or value > best_value:
            best_name = name
            best_value = value
    return best_name, best_value


def sum_by_month(rows, value_field):
    """Calculate totals ordered by month number."""
    monthly = sum_by_group(rows, "month", value_field)
    return dict(sorted(monthly.items()))


def compare_two_groups(rows, group_field, group_a, group_b, value_field):
    """Return totals for two specific groups in a categorical column."""
    totals = sum_by_group(rows, group_field, value_field)
    return totals.get(group_a, 0.0), totals.get(group_b, 0.0)


def calculate_profit_per_unit(rows):
    """Compute gross income per unit (gross_income / quantity) for each row and return its mean."""
    values = [row["gross_income"] / row["quantity"] for row in rows if row["quantity"] > 0]
    return sum(values) / len(values) if values else 0.0


def format_answers(rows):
    """Build the summary text for console output and results/answers.txt."""
    row_count = count_rows(rows)
    total_revenue = sum_field(rows, "total")
    avg_check = average_field(rows, "total")

    category_totals = sum_by_group(rows, "product_line", "total")
    best_category, best_category_val = top_group(category_totals)

    monthly_totals = sum_by_month(rows, "total")
    jan_rev = monthly_totals.get(1, 0.0)
    feb_rev = monthly_totals.get(2, 0.0)
    mar_rev = monthly_totals.get(3, 0.0)

    naypyitaw_rev, yangon_rev = compare_two_groups(
        rows, "city", "Naypyitaw", "Yangon", "total"
    )

    mean_profit_per_unit = calculate_profit_per_unit(rows)

    lines = [
        f"Строк в файле: {row_count}",
        f"Общая выручка (Total): {total_revenue:,.2f} USD",
        f"Средний чек (Total): {avg_check:,.2f} USD",
        f"Самая доходная категория: {best_category} ({best_category_val:,.2f} USD)",
        (
            "Выручка по месяцам: "
            f"Январь — {jan_rev:,.2f} USD, "
            f"Февраль — {feb_rev:,.2f} USD, "
            f"Март — {mar_rev:,.2f} USD"
        ),
        (
            "Сравнение городов: "
            f"Naypyitaw — {naypyitaw_rev:,.2f} USD, "
            f"Yangon — {yangon_rev:,.2f} USD"
        ),
        f"Средняя прибыль с 1 единицы товара (Gross income / Quantity): {mean_profit_per_unit:,.2f} USD",
    ]
    return "\n".join(lines)


def save_answers(text, output_path):
    """Save formatted answers to results/answers.txt."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + "\n", encoding="utf-8")


def run_numpy_analysis(rows):
    """Run required NumPy array, filtering, and 2D table slice operations."""
    print("\n--- NumPy ---")
    values = np.array([row["total"] for row in rows])
    print("Форма массива values:", values.shape)
    print("Среднее и максимум:", round(float(values.mean()), 2), round(float(values.max()), 2))

    above_average = values[values > values.mean()]
    print("Чеков выше среднего:", len(above_average))

    table = np.array([[row["unit_price"], row["quantity"]] for row in rows])
    print("Форма таблицы (цена, количество):", table.shape)
    print("Первые 3 строки и 2 столбца:\n", table[:3, :2])


def build_charts(rows, charts_dir):
    """Generate and save four Matplotlib charts into charts/."""
    out_dir = Path(charts_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Line chart: revenue by month
    monthly = sum_by_month(rows, "total")
    months = [MONTH_NAMES[m] for m in monthly.keys()]
    month_values = list(monthly.values())

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(months, month_values, marker="o", linewidth=2, color="#1f77b4")
    ax.set_title("Выручка супермаркета по месяцам (2019)")
    ax.set_xlabel("Месяц")
    ax.set_ylabel("Выручка, USD")
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.savefig(out_dir / "by_month.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 2. Bar chart: revenue by product category (y-axis starts at 0)
    category_totals = sum_by_group(rows, "product_line", "total")
    sorted_cats = sorted(category_totals.items(), key=lambda x: x[1], reverse=True)
    cat_names = [item[0] for item in sorted_cats]
    cat_values = [item[1] for item in sorted_cats]

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(cat_names, cat_values, color="#2ca02c")
    ax.set_ylim(bottom=0)
    ax.set_title("Выручка по категориям товаров")
    ax.set_xlabel("Категория")
    ax.set_ylabel("Выручка, USD")
    ax.tick_params(axis="x", rotation=20)
    fig.savefig(out_dir / "by_category.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 3. Histogram: distribution of Total check amounts
    totals = [row["total"] for row in rows]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(totals, bins=20, color="#ff7f0e", edgecolor="black", alpha=0.8)
    ax.set_title("Распределение суммы чека (Total)")
    ax.set_xlabel("Сумма чека, USD")
    ax.set_ylabel("Количество покупок")
    fig.savefig(out_dir / "total_hist.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 4. Scatter plot: Unit price vs Total
    prices = [row["unit_price"] for row in rows]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(prices, totals, alpha=0.6, color="#9467bd", edgecolors="none")
    ax.set_title("Зависимость суммы чека от цены единицы товара")
    ax.set_xlabel("Цена за единицу (Unit price), USD")
    ax.set_ylabel("Сумма чека (Total), USD")
    fig.savefig(out_dir / "price_vs_total.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    project_root = Path(__file__).resolve().parent.parent
    data_path = project_root / "data" / "source.csv"
    answers_path = project_root / "results" / "answers.txt"
    charts_dir = project_root / "charts"

    rows = load_sales_data(data_path)

    answers_text = format_answers(rows)
    print(answers_text)
    save_answers(answers_text, answers_path)

    run_numpy_analysis(rows)
    build_charts(rows, charts_dir)
    print(f"\nРезультаты сохранены в {answers_path} и графики в {charts_dir}")


if __name__ == "__main__":
    main()
