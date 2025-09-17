#!/usr/bin/env python3
"""
EXPLAIN分析スクリプト
インデックスなしの状態でクエリプランを分析
"""

import mysql.connector
import json

# データベース接続設定
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'app_user',
    'password': 'app_password',
    'database': 'ecommerce',
    'charset': 'utf8mb4'
}

def analyze_query(query_name, query, params=None):
    """クエリのEXPLAIN分析を実行"""
    print(f"\n{'='*60}")
    print(f"【{query_name}】")
    print(f"{'='*60}")
    print(f"クエリ: {query}")
    if params:
        print(f"パラメータ: {params}")
    
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        # EXPLAIN FORMAT=JSONを実行
        explain_query = f"EXPLAIN FORMAT=JSON {query}"
        if params:
            cursor.execute(explain_query, params)
        else:
            cursor.execute(explain_query)
        
        explain_result = cursor.fetchone()[0]
        explain_data = json.loads(explain_result)
        
        # クエリプランを分析
        analyze_query_plan(explain_data['query_block'])
        
        cursor.close()
        connection.close()
        
        return explain_data
        
    except mysql.connector.Error as err:
        print(f"EXPLAINエラー: {err}")
        return None

def analyze_query_plan(query_block):
    """クエリプランを詳細分析"""
    print(f"\n--- クエリプラン分析 ---")
    
    # 基本情報
    if 'select_id' in query_block:
        print(f"SELECT ID: {query_block['select_id']}")
    
    if 'cost_info' in query_block:
        cost = query_block['cost_info']
        print(f"推定コスト: {cost.get('query_cost', 'N/A')}")
        print(f"読み取り行数: {cost.get('read_cost', 'N/A')}")
        print(f"評価行数: {cost.get('eval_cost', 'N/A')}")
    
    # テーブル情報を分析
    if 'table' in query_block:
        analyze_table_info(query_block['table'])
    elif 'nested_loop' in query_block:
        for i, table_info in enumerate(query_block['nested_loop']):
            print(f"\n--- テーブル {i+1} ---")
            if 'table' in table_info:
                analyze_table_info(table_info['table'])

def analyze_table_info(table_info):
    """テーブル情報を分析"""
    print(f"テーブル名: {table_info.get('table_name', 'N/A')}")
    print(f"アクセスタイプ: {table_info.get('access_type', 'N/A')}")
    print(f"キー: {table_info.get('key', 'N/A')}")
    print(f"使用可能キー: {table_info.get('possible_keys', 'N/A')}")
    print(f"キー長: {table_info.get('key_length', 'N/A')}")
    print(f"参照: {table_info.get('ref', 'N/A')}")
    print(f"行数: {table_info.get('rows_examined_per_scan', 'N/A')}")
    print(f"フィルタリング後行数: {table_info.get('rows_produced_per_join', 'N/A')}")
    
    # コスト情報
    if 'cost_info' in table_info:
        cost = table_info['cost_info']
        print(f"読み取りコスト: {cost.get('read_cost', 'N/A')}")
        print(f"評価コスト: {cost.get('eval_cost', 'N/A')}")
    
    # 使用条件
    if 'used_columns' in table_info:
        print(f"使用カラム: {table_info['used_columns']}")
    
    # インデックス使用状況
    if table_info.get('key') == 'NULL':
        print("⚠️  インデックスが使用されていません（フルテーブルスキャン）")
    else:
        print(f"✅ インデックス '{table_info.get('key')}' を使用")
    
    # 効率性の評価
    rows_examined = table_info.get('rows_examined_per_scan', 0)
    rows_produced = table_info.get('rows_produced_per_join', 0)
    
    if rows_examined > 10000:
        print("⚠️  大量の行をスキャンしています（10,000行以上）")
    elif rows_examined > 1000:
        print("⚠️  中程度の行をスキャンしています（1,000-10,000行）")
    else:
        print("✅ 効率的なスキャンです（1,000行未満）")
    
    if rows_produced > 0 and rows_examined > 0:
        efficiency = (rows_produced / rows_examined) * 100
        print(f"フィルタリング効率: {efficiency:.2f}%")

def main():
    """メイン処理"""
    print("=== EXPLAIN分析開始 ===")
    
    # 分析するクエリのリスト
    queries = [
        {
            'name': '商品一覧表示（ページネーション）',
            'query': """
                SELECT * FROM products 
                WHERE is_active = TRUE 
                ORDER BY created_at DESC 
                LIMIT 20 OFFSET 0
            """,
            'params': None
        },
        {
            'name': 'カテゴリ別商品検索',
            'query': """
                SELECT p.*, c.name as category_name 
                FROM products p 
                JOIN categories c ON p.category_id = c.id 
                WHERE c.name = %s 
                AND p.is_active = TRUE
            """,
            'params': ("Electronics",)
        },
        {
            'name': '価格帯検索',
            'query': """
                SELECT * FROM products 
                WHERE price BETWEEN %s AND %s 
                AND is_active = TRUE 
                ORDER BY price ASC
            """,
            'params': (1000, 5000)
        },
        {
            'name': '人気商品ランキング',
            'query': """
                SELECT p.*, SUM(o.quantity) as total_sold 
                FROM products p 
                LEFT JOIN orders o ON p.id = o.product_id 
                WHERE p.is_active = TRUE 
                GROUP BY p.id 
                ORDER BY total_sold DESC 
                LIMIT 10
            """,
            'params': None
        },
        {
            'name': '複雑な検索（複数条件）',
            'query': """
                SELECT p.*, c.name as category_name 
                FROM products p 
                JOIN categories c ON p.category_id = c.id 
                WHERE p.is_active = TRUE 
                AND p.price BETWEEN %s AND %s 
                AND c.name IN (%s, %s, %s)
                ORDER BY p.created_at DESC 
                LIMIT 50
            """,
            'params': (1000, 10000, "Electronics", "Clothing", "Books")
        }
    ]
    
    results = {}
    
    for query_info in queries:
        result = analyze_query(
            query_info['name'],
            query_info['query'],
            query_info['params']
        )
        results[query_info['name']] = result
    
    # 結果をファイルに保存
    with open('explain_results_before.txt', 'w', encoding='utf-8') as f:
        f.write("EXPLAIN分析結果（インデックスなし）\n")
        f.write("="*50 + "\n\n")
        
        for query_name, result in results.items():
            f.write(f"【{query_name}】\n")
            if result:
                f.write(json.dumps(result, indent=2, ensure_ascii=False))
            else:
                f.write("分析失敗\n")
            f.write("\n" + "-"*50 + "\n\n")
    
    print(f"\n=== EXPLAIN分析完了 ===")
    print(f"結果を explain_results_before.txt に保存しました")

if __name__ == "__main__":
    main()
