# Анализ продаж супермаркета

**Автор:** [Укажите ваше имя и фамилию]

## Данные

В проекте используется открытый CSV-файл `data/source.csv` (датасет `supermarket_Sales.csv` из репозитория `plotly/datasets` на GitHub).  
Файл содержит **1000 записей** о покупках в супермаркетах трёх городов (`Yangon`, `Mandalay`, `Naypyitaw`) за первый квартал 2019 года (январь–март).

## Исследовательский вопрос

**Какие категории товаров, города и месяцы приносят супермаркету наибольшую выручку?**

## Структура проекта

```text
project/
├── README.md
├── data/
│   └── source.csv
├── src/
│   ├── load_data.py
│   └── analysis.py
├── results/
│   └── answers.txt
├── charts/
│   ├── by_month.png
│   ├── by_category.png
│   ├── total_hist.png
│   └── price_vs_total.png
├── dashboard/
│   ├── LINK.txt
│   └── dashboard.png
└── report.md
```

## Как запустить программу

Требуется Python 3 с установленными библиотеками `numpy` и `matplotlib`.

Запуск из корневой папки проекта:

```bash
python src/analysis.py
```

После запуска программа:
1. Читает `data/source.csv` с помощью модуля `src/load_data.py`.
2. Выводит результаты расчётов в консоль и записывает их в `results/answers.txt`.
3. Выполняет блок анализа на базе `NumPy` (массив, фильтрация выше среднего, срез 2D-таблицы).
4. Строит и сохраняет 4 графика `Matplotlib` в папку `charts/`.

## Дашборд в Yandex DataLens

Публичная ссылка на дашборд размещается в [dashboard/LINK.txt](dashboard/LINK.txt), а скриншот дашборда — в `dashboard/dashboard.png`.
