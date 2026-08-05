"""
visualize.py
Đọc dữ liệu đã qua ETL (từ analytics.db) và vẽ biểu đồ.
Không tính toán gì thêm ở đây -- chỉ trực quan hóa kết quả có sẵn.
"""
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

DB_NAME = "analytics.db"


def load_report_data():
    conn = sqlite3.connect(DB_NAME)
    revenue_by_day = pd.read_sql_query("SELECT * FROM revenue_by_day", conn)
    top_items = pd.read_sql_query("SELECT * FROM top_items", conn)
    conn.close()
    return revenue_by_day, top_items


def plot_revenue(revenue_by_day):
    plt.figure(figsize=(10, 5))
    plt.plot(revenue_by_day["date"], revenue_by_day["revenue"], marker="o")
    plt.title("Doanh thu theo ngày")
    plt.xlabel("Ngày")
    plt.ylabel("Doanh thu (VNĐ)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("revenue_by_day.png")
    plt.show()


def plot_top_items(top_items):
    plt.figure(figsize=(8, 5))
    plt.bar(top_items["name"], top_items["total_sold"], color="brown")
    plt.title("Món bán chạy nhất")
    plt.xlabel("Món")
    plt.ylabel("Số lượng bán")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig("top_items.png")
    plt.show()


if __name__ == "__main__":
    revenue_by_day, top_items = load_report_data()
    plot_revenue(revenue_by_day)
    plot_top_items(top_items)