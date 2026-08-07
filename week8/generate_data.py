"""
Part 1: Data Generation
Generates orders.csv, order_items.csv, products.csv, customers.csv
with intentional data quality issues for cleaning practice.
"""
import csv
import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()
random.seed(42)
Faker.seed(42)

N_CUSTOMERS = 600
N_ORDERS = 1500
N_PRODUCTS = 550
N_ORDER_ITEMS = 3500

REGIONS = ["NORTH", "SOUTH", "EAST", "WEST", "CENTRAL"]
STATUSES = ["PLACED", "SHIPPED", "DELIVERED", "CANCELLED", "RETURNED"]
CUSTOMER_TYPES = ["REGULAR", "PREMIUM", "VIP"]
CATEGORIES = {
    "Electronics": ["Mobiles", "Laptops", "Accessories", "Cameras"],
    "Clothing": ["Men", "Women", "Kids", "Footwear"],
    "Home": ["Furniture", "Kitchen", "Decor", "Appliances"],
    "Books": ["Fiction", "NonFiction", "Comics", "Academic"],
}

START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2025, 12, 31)


def random_date(start=START_DATE, end=END_DATE):
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))


def make_bad_email(name):
    """Generate an intentionally invalid email (missing @ or domain)."""
    local = name.lower().replace(" ", ".")
    choice = random.choice(["no_at", "no_domain"])
    if choice == "no_at":
        return f"{local}gmail.com"
    return f"{local}@"


def generate_customers():
    rows = []
    for cid in range(1, N_CUSTOMERS + 1):
        name = fake.name()
        invalid_email = random.random() < 0.02
        email = make_bad_email(name) if invalid_email else fake.email()
        rows.append({
            "customer_id": cid,
            "customer_name": name,
            "email": email,
            "registration_date": random_date(START_DATE, END_DATE - timedelta(days=30)).strftime("%Y-%m-%d"),
            "customer_type": random.choices(CUSTOMER_TYPES, weights=[0.6, 0.3, 0.1])[0],
        })
    return rows


def generate_products():
    rows = []
    for pid in range(1, N_PRODUCTS + 1):
        category = random.choice(list(CATEGORIES.keys()))
        subcategory = random.choice(CATEGORIES[category])
        base_name = fake.word().title() + " " + fake.word().title()
        # Intentionally messy formatting for some rows
        if random.random() < 0.15:
            base_name = f"  {base_name.upper()}  "
        elif random.random() < 0.15:
            base_name = base_name.lower()
        rows.append({
            "product_id": pid,
            "product_name": base_name,
            "category": category,
            "subcategory": subcategory,
            "cost_price": round(random.uniform(50, 5000), 2),
        })
    return rows


def generate_orders(customer_ids):
    rows = []
    order_ids = list(range(1, N_ORDERS + 1))
    for oid in order_ids:
        missing_customer = random.random() < 0.05
        customer_id = "" if missing_customer else random.choice(customer_ids)
        dt = random_date()
        wrong_format = random.random() < 0.10
        order_date = dt.strftime("%d-%m-%Y %H:%M:%S") if wrong_format else dt.strftime("%Y-%m-%d %H:%M:%S")
        rows.append({
            "order_id": oid,
            "customer_id": customer_id,
            "order_date": order_date,
            "status": random.choices(STATUSES, weights=[0.15, 0.2, 0.4, 0.1, 0.15])[0],
            "region_code": random.choice(REGIONS),
        })
    return rows, order_ids


def generate_order_items(order_ids, product_ids):
    rows = []
    for item_id in range(1, N_ORDER_ITEMS + 1):
        negative_qty = random.random() < 0.03
        qty = -random.randint(1, 5) if negative_qty else random.randint(1, 10)
        rows.append({
            "item_id": item_id,
            "order_id": random.choice(order_ids),  # always valid -> referential integrity holds by default
            "product_id": random.choice(product_ids),
            "quantity": qty,
            "unit_price": round(random.uniform(10, 3000), 2),
            "discount_percent": round(random.uniform(0, 100), 1),
        })

    # Deliberately inject a few order_items referencing non-existent orders
    # so check_referential_integrity() has something to catch.
    max_order_id = max(order_ids)
    for i in range(5):
        rows.append({
            "item_id": N_ORDER_ITEMS + i + 1,
            "order_id": max_order_id + 100 + i,  # does not exist in orders.csv
            "product_id": random.choice(product_ids),
            "quantity": random.randint(1, 5),
            "unit_price": round(random.uniform(10, 3000), 2),
            "discount_percent": round(random.uniform(0, 100), 1),
        })
    return rows


def write_csv(path, rows, fieldnames):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    customers = generate_customers()
    products = generate_products()

    customer_ids = [c["customer_id"] for c in customers]
    product_ids = [p["product_id"] for p in products]

    orders, order_ids = generate_orders(customer_ids)
    order_items = generate_order_items(order_ids, product_ids)

    write_csv("customers.csv", customers,
              ["customer_id", "customer_name", "email", "registration_date", "customer_type"])
    write_csv("products.csv", products,
              ["product_id", "product_name", "category", "subcategory", "cost_price"])
    write_csv("orders.csv", orders,
              ["order_id", "customer_id", "order_date", "status", "region_code"])
    write_csv("order_items.csv", order_items,
              ["item_id", "order_id", "product_id", "quantity", "unit_price", "discount_percent"])

    print(f"customers.csv: {len(customers)} rows")
    print(f"products.csv: {len(products)} rows")
    print(f"orders.csv: {len(orders)} rows")
    print(f"order_items.csv: {len(order_items)} rows")


if __name__ == "__main__":
    main()
