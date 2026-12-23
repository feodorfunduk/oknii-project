import os
import numpy as np
import matplotlib.pyplot as plt

from load_data import load_sales_data



MONTH_NAMES = {
    1: "Январь",
    2: "Февраль",
    3: "Март",
}


def sum_field(rows, field):
    total = 0
    for row in rows:
        total += row[field]
    return total


def average_field(rows, field):
    if not rows:
        return 0
    return sum_field(rows, field) / len(rows)


def sum_by_group(rows, group_field, value_field):
    totals = {}
    for row in rows:
        key = row[group_field]
        totals[key] = totals.get(key, 0) + row[value_field]
    return totals


def top_group(totals):
    best_name = None
    best_value = None
    for name, value in totals.items():
        if best_value is None or value > best_value:
            best_name = name
            best_value = value
    return best_name, best_value


def calculate_profit_per_unit(rows):
    total = 0
    count = 0
    for row in rows:
        if row["quantity"] > 0:
            total += row["gross_income"] / row["quantity"]
            count += 1
    if count == 0:
        return 0
    return total / count


def format_answers(rows):
    row_count = len(rows)
    total_revenue = sum_field(rows, "total")
    avg_check = average_field(rows, "total")

    category_totals = sum_by_group(rows, "product_line", "total")
    best_category, best_category_val = top_group(category_totals)

    monthly_totals = sum_by_group(rows, "month", "total")
    jan_rev = monthly_totals.get(1, 0)
    feb_rev = monthly_totals.get(2, 0)
    mar_rev = monthly_totals.get(3, 0)

    city_totals = sum_by_group(rows, "city", "total")
    naypyitaw_rev = city_totals.get("Naypyitaw", 0)
    yangon_rev = city_totals.get("Yangon", 0)

    mean_profit_per_unit = calculate_profit_per_unit(rows)

    lines = [
        f"Строк в файле: {row_count}",
        f"Общая выручка (Total): {round(total_revenue, 2)} USD",
        f"Средний чек (Total): {round(avg_check, 2)} USD",
        f"Самая доходная категория: {best_category} ({round(best_category_val, 2)} USD)",
        f"Выручка по месяцам: Январь — {round(jan_rev, 2)} USD, Февраль — {round(feb_rev, 2)} USD, Март — {round(mar_rev, 2)} USD",
        f"Сравнение городов: Naypyitaw — {round(naypyitaw_rev, 2)} USD, Yangon — {round(yangon_rev, 2)} USD",
        f"Средняя прибыль с 1 единицы товара: {round(mean_profit_per_unit, 2)} USD",
    ]
    return "\n".join(lines)


def save_answers(text, output_path):
    os.makedirs("results", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(text + "\n")


def run_numpy_analysis(rows):
    print("\n--- NumPy ---")
    values = np.array([row["total"] for row in rows])
    print("Форма массива values:", values.shape)
    print("Среднее и максимум:", round(values.mean(), 2), round(values.max(), 2))

    above_average = values[values > values.mean()]
    print("Чеков выше среднего:", len(above_average))

    table = np.array([[row["unit_price"], row["quantity"]] for row in rows])
    print("Форма таблицы (цена, количество):", table.shape)
    print("Первые 3 строки и 2 столбца:\n", table[:3, :2])


def build_charts(rows, charts_dir):
    os.makedirs(charts_dir, exist_ok=True)

    monthly = sum_by_group(rows, "month", "total")
    month_nums = sorted(monthly.keys())
    months = [MONTH_NAMES[m] for m in month_nums]
    month_values = [monthly[m] for m in month_nums]

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(months, month_values, marker="o", linewidth=2, color="#1f77b4")
    ax.set_title("Выручка супермаркета по месяцам (2019)")
    ax.set_xlabel("Месяц")
    ax.set_ylabel("Выручка, USD")
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.savefig(f"{charts_dir}/by_month.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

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
    fig.savefig(f"{charts_dir}/by_category.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    totals = [row["total"] for row in rows]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(totals, bins=20, color="#ff7f0e", edgecolor="black", alpha=0.8)
    ax.set_title("Распределение суммы чека (Total)")
    ax.set_xlabel("Сумма чека, USD")
    ax.set_ylabel("Количество покупок")
    fig.savefig(f"{charts_dir}/total_hist.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    prices = [row["unit_price"] for row in rows]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(prices, totals, alpha=0.6, color="#9467bd", edgecolors="none")
    ax.set_title("Зависимость суммы чека от цены единицы товара")
    ax.set_xlabel("Цена за единицу (Unit price), USD")
    ax.set_ylabel("Сумма чека (Total), USD")
    fig.savefig(f"{charts_dir}/price_vs_total.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    if not os.path.exists("data/source.csv"):
        os.chdir("..")

    data_path = "data/source.csv"
    answers_path = "results/answers.txt"
    charts_dir = "charts"

    rows = load_sales_data(data_path)

    answers_text = format_answers(rows)
    print(answers_text)
    save_answers(answers_text, answers_path)

    run_numpy_analysis(rows)
    build_charts(rows, charts_dir)
    print("\nРезультаты и графики сохранены")


if __name__ == "__main__":
    main()
