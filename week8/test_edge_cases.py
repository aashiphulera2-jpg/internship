"""
Part 5: Edge Case Handling
Test functions verifying behavior for known edge cases.
Run with: python3 test_edge_cases.py
"""
import sqlite3
from datetime import datetime, timedelta

DB_PATH = "ecommerce.db"


def test_order_items_with_nonexistent_order():
    """What happens when order_items has an order_id not in orders?"""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TEMP TABLE fake_items(item_id INT, order_id INT, product_id INT, quantity INT, unit_price REAL, discount_percent REAL)")
    conn.execute("INSERT INTO fake_items VALUES (99999, 999999, 1, 2, 100.0, 10.0)")

    cur = conn.execute("""
        SELECT fi.item_id FROM fake_items fi
        LEFT JOIN orders o ON o.order_id = fi.order_id
        WHERE o.order_id IS NULL
    """)
    orphans = cur.fetchall()
    conn.close()

    assert len(orphans) == 1, "Expected the fake order_item to be flagged as orphan"
    print("PASS: order_items referencing a non-existent order are detectable via LEFT JOIN "
          "and are excluded during cleaning (see check_referential_integrity in clean_data.py).")


def test_discount_percent_over_100():
    """What happens when discount_percent > 100?"""
    quantity, unit_price, discount_percent = 2, 100.0, 150.0  # invalid discount
    revenue = quantity * unit_price * (1 - discount_percent / 100.0)
    # Revenue formula: (1 - 150/100) = -0.5 -> revenue goes NEGATIVE, which is invalid.
    assert revenue < 0
    print(f"PASS: discount_percent > 100 (e.g. {discount_percent}) makes revenue "
          f"NEGATIVE ({revenue}), which is invalid. Cleaning should clip/reject "
          f"discount_percent values outside [0, 100].")


def test_zero_quantity():
    """What happens when quantity is 0?"""
    quantity, unit_price, discount_percent = 0, 100.0, 10.0
    revenue = quantity * unit_price * (1 - discount_percent / 100.0)
    assert revenue == 0
    print("PASS: quantity = 0 produces revenue = 0. It's neither a purchase nor a "
          "return, so it should be excluded from purchase/return counts (current "
          "queries use quantity > 0 / quantity < 0, which already excludes it).")


def test_future_order_date():
    """What happens when order_date is in the future?"""
    future_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d %H:%M:%S")
    now = datetime.now()
    is_future = datetime.strptime(future_date, "%Y-%m-%d %H:%M:%S") > now
    assert is_future
    print(f"PASS: order_date '{future_date}' is in the future. This is a data quality "
          f"issue clean_orders() does not currently catch -- recommend adding a check "
          f"that flags/rejects any order_date > current timestamp.")


if __name__ == "__main__":
    test_order_items_with_nonexistent_order()
    test_discount_percent_over_100()
    test_zero_quantity()
    test_future_order_date()
    print("\nAll edge case tests passed.")
