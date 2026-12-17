import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "flower_shop.db"


# Задние 2
def get_customers_by_city(city: str):
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customers WHERE city = ?", (city,))
        return cursor.fetchall()
    finally:
        conn.close()


# Задние 3
def get_flowers_in_stock(flower_type= 'Розы'):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            "SELECT name, price, stock FROM flowers WHERE category = ? ORDER BY name",
            (flower_type,)
        )
        return [f"{r['name']} — {r['price']} руб. (на складе: {r['stock']} шт.)." for r in rows]
    finally:
        conn.close()


# Задание 10
def create_order(customer_id: int, flower_id: int, qty: int, order_date: str):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row
        with conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE flowers SET stock = stock - ? WHERE id = ? AND stock >= ?",
                (qty, flower_id, qty),
            )
            if cursor.rowcount == 0:
                raise ValueError("Недостаточно товара на складе")
            cursor.execute(
                "INSERT INTO orders (customer_id, flower_id, quantity, order_date) "
                "VALUES (?, ?, ?, ?)",
                (customer_id, flower_id, qty, order_date),
            )
            return cursor.lastrowid


# print (create_order(1, 1 ,1, '2026-10-10'))




