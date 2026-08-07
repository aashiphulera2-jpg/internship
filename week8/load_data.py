"""
Loads cleaned CSVs into a SQLite database (ecommerce.db).
Run after clean_data.py.
"""
import sqlite3
import pandas as pd

DB_PATH = "ecommerce.db"


def load():
    conn = sqlite3.connect(DB_PATH)
    pd.read_csv("customers_clean.csv").to_sql("customers", conn, if_exists="replace", index=False)
    pd.read_csv("products_clean.csv").to_sql("products", conn, if_exists="replace", index=False)
    pd.read_csv("orders_clean.csv").to_sql("orders", conn, if_exists="replace", index=False)
    pd.read_csv("order_items_clean.csv").to_sql("order_items", conn, if_exists="replace", index=False)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_oi_order ON order_items(order_id)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_oi_product ON order_items(product_id)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id)")
    conn.commit()
    conn.close()
    print(f"Loaded cleaned data into {DB_PATH}")


if __name__ == "__main__":
    load()
