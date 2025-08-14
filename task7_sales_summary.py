import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

DB_PATH = "sales_data.db"
CHART_PATH = "sales_chart.png"

def ensure_db(db_path: str):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_date TEXT NOT NULL,
        product TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        price REAL NOT NULL
    );
    """)
    cur.execute("SELECT COUNT(*) FROM sales;")
    (count_rows,) = cur.fetchone()
    if count_rows == 0:
        sample_rows = [
            ("2025-08-01", "Notebook", 5, 50.0),
            ("2025-08-01", "Pen", 15, 10.0),
            ("2025-08-02", "Notebook", 3, 50.0),
            ("2025-08-02", "Marker", 6, 25.0),
            ("2025-08-03", "Pen", 20, 10.0),
            ("2025-08-03", "Stapler", 2, 120.0),
            ("2025-08-04", "Notebook", 4, 50.0),
            ("2025-08-04", "Marker", 7, 25.0),
            ("2025-08-05", "Pen", 12, 10.0),
            ("2025-08-05", "Stapler", 1, 120.0),
            ("2025-08-06", "Notebook", 6, 50.0),
            ("2025-08-06", "Pen", 10, 10.0),
        ]
        cur.executemany(
            "INSERT INTO sales (order_date, product, quantity, price) VALUES (?, ?, ?, ?);",
            sample_rows
        )
        conn.commit()
    conn.close()

def main():
    ensure_db(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    query_by_product = """
    SELECT 
        product, 
        SUM(quantity) AS total_qty, 
        ROUND(SUM(quantity * price), 2) AS revenue
    FROM sales
    GROUP BY product
    ORDER BY revenue DESC;
    """
    query_overall = """
    SELECT 
        SUM(quantity) AS total_qty_all,
        ROUND(SUM(quantity * price), 2) AS revenue_all
    FROM sales;
    """
    df_by_product = pd.read_sql_query(query_by_product, conn)
    df_overall = pd.read_sql_query(query_overall, conn)
    conn.close()

    print("Product-wise totals:")
    print(df_by_product.to_string(index=False))
    print("\nOverall totals:")
    print(df_overall.to_string(index=False))

    # Plot using matplotlib (single plot, no specific colors)
    plt.figure()
    plt.bar(df_by_product["product"], df_by_product["revenue"])
    plt.title("Revenue by Product")
    plt.xlabel("Product")
    plt.ylabel("Revenue")
    plt.tight_layout()
    plt.savefig(CHART_PATH)
    print(f"Saved chart to {CHART_PATH}")

if __name__ == "__main__":
    main()
