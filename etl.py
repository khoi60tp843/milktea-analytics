"""
etl.py
Pipeline ETL: Extract -> Transform -> Load
Bước này: chỉ làm EXTRACT trước, chạy thử xem dữ liệu thô trông ra sao.
"""
import sqlite3
import pandas as pd

SOURCE_DB = "milktea.db"


def extract():
    """Đọc dữ liệu thô từ database giao dịch (milktea.db)."""
    conn = sqlite3.connect(SOURCE_DB)

    orders_df = pd.read_sql_query("SELECT * FROM orders", conn)
    order_items_df = pd.read_sql_query("SELECT * FROM order_items", conn)
    menu_df = pd.read_sql_query("SELECT * FROM menu_items", conn)

    conn.close()
    return orders_df, order_items_df, menu_df


def transform(orders_df, order_items_df, menu_df):
    """Biến dữ liệu thô thành 2 báo cáo: doanh thu theo ngày, và món bán chạy nhất."""

    # Nối order_items với menu_items để biết mỗi dòng item có giá bao nhiêu
    merged = order_items_df.merge(menu_df, left_on="item_id", right_on="id", suffixes=("", "_menu"))
    merged["line_total"] = merged["price"] * merged["quantity"]

    # Nối tiếp với orders để biết mỗi dòng item thuộc ngày nào
    merged = merged.merge(orders_df, left_on="order_id", right_on="id", suffixes=("", "_order"))
    merged["date"] = pd.to_datetime(merged["created_at"]).dt.date

    # --- Báo cáo 1: Doanh thu theo ngày ---
    revenue_by_day = (
        merged.groupby("date")["line_total"]
        .sum()
        .reset_index()
        .rename(columns={"line_total": "revenue"})
        .sort_values("date")
    )

    # --- Báo cáo 2: Món bán chạy nhất (theo tổng số lượng bán) ---
    top_items = (
        merged.groupby("name")["quantity"]
        .sum()
        .reset_index()
        .rename(columns={"quantity": "total_sold"})
        .sort_values("total_sold", ascending=False)
    )

    return revenue_by_day, top_items


def load(revenue_by_day, top_items):
    """Lưu kết quả đã xử lý vào 1 database RIÊNG cho báo cáo (tách khỏi DB giao dịch gốc)."""
    conn = sqlite3.connect("analytics.db")

    revenue_by_day.to_sql("revenue_by_day", conn, if_exists="replace", index=False)
    top_items.to_sql("top_items", conn, if_exists="replace", index=False)

    conn.close()

    
if __name__ == "__main__":
    print("Đang chạy pipeline ETL...")

    orders_df, order_items_df, menu_df = extract()
    print(f"Extract xong: {len(orders_df)} đơn hàng, {len(order_items_df)} dòng chi tiết")

    revenue_by_day, top_items = transform(orders_df, order_items_df, menu_df)
    print("Transform xong.")

    load(revenue_by_day, top_items)
    print("Load xong. Kết quả đã lưu vào analytics.db")