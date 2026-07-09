"""
generate_data.py
Sinh dữ liệu giả: tạo 1 database milktea.db mới,
mô phỏng ~300 đơn hàng trải dài trong 3 tháng qua.
Đây đóng vai trò "nguồn dữ liệu thô" cho pipeline ETL sau này.
"""
import sqlite3
import random
from datetime import datetime, timedelta

DB_NAME = "milktea.db"

MENU = [
    ("Trà sữa truyền thống", 25000),
    ("Trà sữa matcha", 30000),
    ("Trà sữa Thái xanh", 28000),
    ("Hồng trà chanh sả", 22000),
    ("Trà sữa socola", 27000),
]

NAMES = ["An", "Bình", "Chi", "Dũng", "Hoa", "Khôi", "Linh", "Minh", "Nga", "Phúc"]


def create_schema(conn):
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS order_items")
    cur.execute("DROP TABLE IF EXISTS orders")
    cur.execute("DROP TABLE IF EXISTS menu_items")

    cur.execute("""
        CREATE TABLE menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price INTEGER NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (item_id) REFERENCES menu_items(id)
        )
    """)
    conn.commit()


def seed_menu(conn):
    cur = conn.cursor()
    cur.executemany(
        "INSERT INTO menu_items (name, price) VALUES (?, ?)", MENU
    )
    conn.commit()


def random_datetime_within_last_days(days):
    """Trả về 1 thời điểm ngẫu nhiên trong khoảng `days` ngày gần đây."""
    now = datetime.now()
    random_seconds = random.randint(0, days * 24 * 3600)
    return now - timedelta(seconds=random_seconds)


def generate_orders(conn, num_orders=300):
    cur = conn.cursor()
    menu_ids = [row[0] for row in cur.execute("SELECT id FROM menu_items")]

    for _ in range(num_orders):
        name = random.choice(NAMES)
        order_time = random_datetime_within_last_days(90)  # 3 tháng gần đây

        cur.execute(
            "INSERT INTO orders (customer_name, created_at) VALUES (?, ?)",
            (name, order_time.strftime("%Y-%m-%d %H:%M:%S")),
        )
        order_id = cur.lastrowid

        # Mỗi đơn có 1-3 món khác nhau
        num_items_in_order = random.randint(1, 3)
        chosen_items = random.sample(menu_ids, num_items_in_order)

        for item_id in chosen_items:
            quantity = random.randint(1, 3)
            cur.execute(
                "INSERT INTO order_items (order_id, item_id, quantity) VALUES (?, ?, ?)",
                (order_id, item_id, quantity),
            )

    conn.commit()


if __name__ == "__main__":
    conn = sqlite3.connect(DB_NAME)
    create_schema(conn)
    seed_menu(conn)
    generate_orders(conn, num_orders=300)
    conn.close()
    print(f"Đã tạo xong {DB_NAME} với 300 đơn hàng giả trong 3 tháng gần đây.")