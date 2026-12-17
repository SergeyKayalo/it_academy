import sqlite3
from textwrap import dedent
import allure

import pytest

from db_func import get_customers_by_city, get_flowers_in_stock, create_order

SQL_FLOWERS_IN_ORDERS = dedent("""
    SELECT DISTINCT f.name, f.price, f.stock
      FROM flowers AS f
      JOIN orders AS o ON o.flower_id = f.id
     WHERE f.price > 6 AND f.stock > 50
     ORDER BY f.stock
""")

SQL_FLOWERS_INSERT_PION = dedent("""
    INSERT INTO flowers
    (name, category, price, stock)
    VALUES ("Пион розовый", "Пионы", 14.50, 40)
""")

SQL_FLOWERS_ADD_10_PERCENT_ROSES = dedent("""
    UPDATE flowers SET price = price * 1.1
    WHERE category = 'РОЗЫ'
""")

SQL_SELECT_WITH_JOIN = dedent("""
    SELECT o.order_date, c.full_name, f.name, o.quantity, price * quantity AS total  FROM orders as o
    LEFT JOIN customers AS c ON c.id = o.customer_id
    LEFT JOIN flowers AS f ON f.id = o.flower_id
""")

SQL_SELECT_ORDERS_BY_QUANTITY = dedent("""
    SELECT c.full_name, SUM(o.quantity) FROM orders as o
    LEFT JOIN customers AS c ON c.id = o.customer_id
    LEFT JOIN flowers AS f ON f.id = o.flower_id
    GROUP BY full_name
    HAVING SUM(o.quantity)>15
""")

SQL_SELECT_ORDERS_BY_CATEGORY = dedent("""
    SELECT f.category, price * COALESCE(quantity, 0) AS total  FROM flowers as f
    LEFT JOIN orders AS o ON f.id = o.flower_id
    GROUP BY f.category
""")

@allure.epic("Test mysql database epic")
@allure.feature("Task 1 feature")
@allure.story("Task 1 story")
@allure.severity(allure.severity_level.CRITICAL)
def test_flowers_in_orders(cursor):
    # Задание 1
    cursor.execute(SQL_FLOWERS_IN_ORDERS)
    rows = cursor.fetchall()
    print ([row['name'] for row in rows])
    # проверяем, что ответ не пустой
    assert rows
    # проверяем, что в ответе первая Белая роза
    with allure.step("проверяем, что в ответе первая Белая роза"):
        assert rows[0]["name"] == "Белая роза"
    # проверяем соответствие параметрам
    with allure.step("Проверяю цену и наличие на складе в соответствии с тз"):
        assert all(row["price"] > 6 and row["stock"] > 50 for row in rows)
    # проверяем соответствие сортировке
    stocks = [row["stock"] for row in rows]
    assert stocks == sorted(stocks)


def test_get_customers_by_city():
    # Задание 2 - тесты функции
    db_city = get_customers_by_city("Минск")
    # проверяем, что ответ не пустой
    assert db_city
    # проверяем количество строк
    assert len(db_city) == 3
    # проверяем первый кортеж
    assert db_city[0] == (1, 'Анна Смирнова', '+375291112233', 'Минск')

@allure.severity(allure.severity_level.MINOR)
def test_get_customers_by_city_negative():
    # Задание 2 - тесты функции
    db_city = get_customers_by_city("Могилёв")
    # проверяем, что ответ пустой
    assert db_city == []


def test_get_flowers_in_stock():
    # Задние 3 - тесты функции
    row = get_flowers_in_stock()
    # проверяем наличие ответа
    assert row
    # вывод результата в консоль (по тз)
    for line in row:
        print(line)
        assert line
    # должно быть 2 ответа
    assert len(row) == 2



def test_insert_flower(cursor):
    # Задание 4
    cursor.execute(SQL_FLOWERS_INSERT_PION)
    assert cursor.lastrowid



def test_add_10_percent_to_roses(cursor):
    # Задание 5
    cursor.execute("SELECT * FROM flowers WHERE category = 'Розы'")
    rows = cursor.fetchall()
    assert rows
    price_before_10_percent_first = rows[0]['price']
    price_before_10_percent_last = rows[1]['price']
    cursor.execute("UPDATE flowers SET price = price * 1.1 WHERE category = 'Розы'")
    cursor.execute("SELECT * FROM flowers WHERE category = 'Розы'")
    rows = cursor.fetchall()
    assert rows
    # проверяем подорожание на 10%
    assert rows[0]['price'] == price_before_10_percent_first * 1.1
    assert rows[1]['price'] == price_before_10_percent_last * 1.1
    #cursor.commit() - не комитим, а откатываемся в фикстуре



def test_delete_old_orders(cursor):
    # Задание 6
    cursor.execute("DELETE FROM orders WHERE order_date < '2026-12-11'")
    assert cursor.rowcount

# Задание 7
def test_select_with_join(cursor):
    cursor.execute(SQL_SELECT_WITH_JOIN)
    rows = cursor.fetchall()
    assert rows
    assert tuple(rows[0]) == ('2026-12-10', 'Анна Смирнова', 'Красная роза',15,112.5)

# Задание 8
def test_select_orders_by_quantity(cursor):
    cursor.execute(SQL_SELECT_ORDERS_BY_QUANTITY)
    rows = cursor.fetchall()
    assert rows
    #assert tuple(rows[0]) ==  ('Анна Смирнова', 27)
    assert len(rows) >= 2

# Задание 9
def test_select_orders_by_category(cursor):
    cursor.execute(SQL_SELECT_ORDERS_BY_CATEGORY)
    rows = cursor.fetchall()
    assert rows
    assert tuple(rows[0]) ==  ('Горшечные' ,45.0)
    # проверка наличия суммы для категории без заказов
    #assert rows[3]['total'] == 0.0
    #assert len(rows) == 7


def test_order_flowers_positive(cursor):
    before = cursor.execute("SELECT COUNT(*) AS cnt FROM orders").fetchone()["cnt"]
    create_order(1, 1, 1, "2026-10-10")
    after = cursor.execute("SELECT COUNT(*) AS cnt FROM orders").fetchone()["cnt"]
    assert after == before + 1


def test_order_flowers_negative(cursor):
    try:
        customer_id, flower_id, qty, order_date = 1, 3, 1000, "2026-10-10"
        with allure.step(
                f"Выполняем create_order(customer_id={customer_id}, flower_id={flower_id}, "
                f"qty={qty}, order_date='{order_date}')"
        ):
            create_order(customer_id, flower_id, qty, order_date)
    except ValueError:
        pass
    else:
        pytest.fail("Ожидалось ValueError при нехватке товара")










