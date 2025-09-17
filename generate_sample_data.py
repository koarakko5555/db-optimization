#!/usr/bin/env python3
"""
サンプルデータ生成スクリプト
ECサイトの商品、カテゴリ、注文データを生成
"""

import mysql.connector
import random
import string
from datetime import datetime, timedelta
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

def generate_random_string(length):
    """ランダムな文字列を生成"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

def generate_categories(cursor, count=20):
    """カテゴリデータを生成"""
    categories = [
        'Electronics', 'Clothing', 'Books', 'Home & Garden', 'Sports',
        'Beauty', 'Toys', 'Automotive', 'Health', 'Food',
        'Furniture', 'Jewelry', 'Music', 'Movies', 'Games',
        'Office', 'Pet Supplies', 'Tools', 'Baby', 'Travel'
    ]
    
    for i in range(count):
        name = categories[i] if i < len(categories) else f'Category_{i+1}'
        cursor.execute(
            "INSERT INTO categories (name) VALUES (%s)",
            (name,)
        )
    print(f"Generated {count} categories")

def generate_products(cursor, count=100000):
    """商品データを生成"""
    # カテゴリIDを取得
    cursor.execute("SELECT id FROM categories")
    category_ids = [row[0] for row in cursor.fetchall()]
    
    # 商品名のサンプル
    product_names = [
        'Smartphone', 'Laptop', 'Headphones', 'Camera', 'Tablet',
        'T-Shirt', 'Jeans', 'Sneakers', 'Jacket', 'Dress',
        'Novel', 'Textbook', 'Magazine', 'Comic', 'Dictionary',
        'Chair', 'Table', 'Lamp', 'Sofa', 'Bed'
    ]
    
    for i in range(count):
        name = f"{random.choice(product_names)} {generate_random_string(8)}"
        price = round(random.uniform(100, 50000), 2)
        category_id = random.choice(category_ids)
        stock_quantity = random.randint(0, 1000)
        is_active = random.choice([True, True, True, False])  # 75%がアクティブ
        
        # ランダムな作成日時（過去1年間）
        days_ago = random.randint(0, 365)
        created_at = datetime.now() - timedelta(days=days_ago)
        
        cursor.execute(
            """INSERT INTO products (name, price, category_id, stock_quantity, is_active, created_at) 
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (name, price, category_id, stock_quantity, is_active, created_at)
        )
        
        if (i + 1) % 10000 == 0:
            print(f"Generated {i + 1} products...")
    
    print(f"Generated {count} products")

def generate_orders(cursor, count=500000):
    """注文データを生成"""
    # 商品IDを取得（アクティブな商品のみ）
    cursor.execute("SELECT id, price FROM products WHERE is_active = TRUE")
    products = cursor.fetchall()
    
    if not products:
        print("No active products found. Skipping order generation.")
        return
    
    for i in range(count):
        product_id, product_price = random.choice(products)
        quantity = random.randint(1, 10)
        total_amount = round(product_price * quantity, 2)
        
        # ランダムな作成日時（過去6ヶ月間）
        days_ago = random.randint(0, 180)
        created_at = datetime.now() - timedelta(days=days_ago)
        
        cursor.execute(
            """INSERT INTO orders (product_id, quantity, total_amount, created_at) 
               VALUES (%s, %s, %s, %s)""",
            (product_id, quantity, total_amount, created_at)
        )
        
        if (i + 1) % 50000 == 0:
            print(f"Generated {i + 1} orders...")
    
    print(f"Generated {count} orders")

def main():
    """メイン処理"""
    print("Starting sample data generation...")
    start_time = time.time()
    
    try:
        # データベース接続
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        print("Connected to database")
        
        # 既存データをクリア
        print("Clearing existing data...")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("TRUNCATE TABLE orders")
        cursor.execute("TRUNCATE TABLE products")
        cursor.execute("TRUNCATE TABLE categories")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        
        # データ生成
        generate_categories(cursor, 20)
        connection.commit()
        
        generate_products(cursor, 100000)
        connection.commit()
        
        generate_orders(cursor, 500000)
        connection.commit()
        
        # 統計情報を表示
        cursor.execute("SELECT COUNT(*) FROM categories")
        category_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM products")
        product_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM orders")
        order_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM products WHERE is_active = TRUE")
        active_product_count = cursor.fetchone()[0]
        
        print("\n=== Data Generation Complete ===")
        print(f"Categories: {category_count:,}")
        print(f"Products: {product_count:,} (Active: {active_product_count:,})")
        print(f"Orders: {order_count:,}")
        
        elapsed_time = time.time() - start_time
        print(f"Generation time: {elapsed_time:.2f} seconds")
        
    except mysql.connector.Error as err:
        print(f"Database error: {err}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'connection' in locals() and connection.is_connected():
            cursor.close()
            connection.close()
            print("Database connection closed")

if __name__ == "__main__":
    main()
