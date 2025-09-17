#!/usr/bin/env python3
"""
データ整合性確認スクリプト
"""

import mysql.connector
import time

# データベース接続設定
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'app_user',
    'password': 'app_password',
    'database': 'ecommerce',
    'charset': 'utf8mb4'
}

def verify_data():
    """データの整合性を確認"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        print("=== データ整合性確認 ===")
        
        # テーブルごとのレコード数
        tables = ['categories', 'products', 'orders']
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"{table}: {count:,} 件")
        
        # アクティブな商品数
        cursor.execute("SELECT COUNT(*) FROM products WHERE is_active = TRUE")
        active_count = cursor.fetchone()[0]
        print(f"アクティブな商品: {active_count:,} 件")
        
        # カテゴリ別商品数
        cursor.execute("""
            SELECT c.name, COUNT(p.id) as product_count 
            FROM categories c 
            LEFT JOIN products p ON c.id = p.category_id 
            GROUP BY c.id, c.name 
            ORDER BY product_count DESC 
            LIMIT 5
        """)
        print("\n=== カテゴリ別商品数（上位5位） ===")
        for row in cursor.fetchall():
            print(f"{row[0]}: {row[1]:,} 件")
        
        # 価格帯別商品数
        cursor.execute("""
            SELECT 
                CASE 
                    WHEN price < 1000 THEN '1,000円未満'
                    WHEN price < 5000 THEN '1,000-5,000円'
                    WHEN price < 10000 THEN '5,000-10,000円'
                    WHEN price < 50000 THEN '10,000-50,000円'
                    ELSE '50,000円以上'
                END as price_range,
                COUNT(*) as count
            FROM products 
            WHERE is_active = TRUE
            GROUP BY 
                CASE 
                    WHEN price < 1000 THEN '1,000円未満'
                    WHEN price < 5000 THEN '1,000-5,000円'
                    WHEN price < 10000 THEN '5,000-10,000円'
                    WHEN price < 50000 THEN '10,000-50,000円'
                    ELSE '50,000円以上'
                END
            ORDER BY MIN(price)
        """)
        print("\n=== 価格帯別商品数 ===")
        for row in cursor.fetchall():
            print(f"{row[0]}: {row[1]:,} 件")
        
        # 注文統計
        cursor.execute("SELECT COUNT(*), SUM(quantity), SUM(total_amount) FROM orders")
        order_stats = cursor.fetchone()
        print(f"\n=== 注文統計 ===")
        print(f"総注文数: {order_stats[0]:,} 件")
        print(f"総注文数量: {order_stats[1]:,} 個")
        print(f"総売上金額: ¥{order_stats[2]:,.2f}")
        
        # 外部キー制約の確認
        cursor.execute("""
            SELECT 
                TABLE_NAME,
                COLUMN_NAME,
                CONSTRAINT_NAME,
                REFERENCED_TABLE_NAME,
                REFERENCED_COLUMN_NAME
            FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE 
            WHERE REFERENCED_TABLE_SCHEMA = 'ecommerce'
            ORDER BY TABLE_NAME
        """)
        print("\n=== 外部キー制約 ===")
        for row in cursor.fetchall():
            print(f"{row[0]}.{row[1]} -> {row[3]}.{row[4]}")
        
        print("\n=== データ整合性確認完了 ===")
        
    except mysql.connector.Error as err:
        print(f"Database error: {err}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'connection' in locals() and connection.is_connected():
            cursor.close()
            connection.close()

if __name__ == "__main__":
    verify_data()
