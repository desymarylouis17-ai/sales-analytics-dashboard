import csv
import random
from datetime import datetime, timedelta

random.seed(42)

CATEGORIES = ["Electronics", "Clothing", "Groceries", "Furniture", "Toys", "Books"]
REGIONS = ["North", "South", "East", "West"]
PRODUCTS = {
    "Electronics": ["Headphones", "Smartphone", "Laptop", "Smartwatch"],
    "Clothing": ["T-Shirt", "Jeans", "Jacket", "Shoes"],
    "Groceries": ["Rice", "Cooking Oil", "Snacks", "Beverages"],
    "Furniture": ["Chair", "Table", "Sofa", "Bookshelf"],
    "Toys": ["Puzzle", "Action Figure", "Board Game", "Remote Car"],
    "Books": ["Novel", "Textbook", "Comic", "Cookbook"],
}

def random_date(start, end):
    delta = end - start
    random_days = random.randint(0, delta.days)
    return start + timedelta(days=random_days)

def generate_rows(n=500):
    start_date = datetime(2025, 1, 1)
    end_date = datetime(2025, 12, 31)
    rows = []
    for i in range(1, n + 1):
        category = random.choice(CATEGORIES)
        product = random.choice(PRODUCTS[category])
        region = random.choice(REGIONS)
        date = random_date(start_date, end_date)
        quantity = random.randint(1, 10)
        unit_price = round(random.uniform(5, 500), 2)
        revenue = round(quantity * unit_price, 2)
        rows.append({
            "order_id": i,
            "date": date.strftime("%Y-%m-%d"),
            "category": category,
            "product": product,
            "region": region,
            "quantity": quantity,
            "unit_price": unit_price,
            "revenue": revenue,
        })
    return rows

def main():
    rows = generate_rows(500)
    fieldnames = ["order_id", "date", "category", "product", "region",
                  "quantity", "unit_price", "revenue"]
    with open("sales_data.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Generated sales_data.csv with {len(rows)} rows.")

if __name__ == "__main__":
    main()