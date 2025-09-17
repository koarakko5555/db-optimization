#!/usr/bin/env python3
"""
パフォーマンス測定スクリプト
インデックスなしの状態でクエリ性能を測定
"""

import mysql.connector
import time
import statistics
from datetime import datetime

# データベース接続設定
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'app_user',
    'password': 'app_password',
    'database': 'ecommerce',
    'charset': 'utf8mb4'
}

class PerformanceTester:
    def __init__(self):
        self.connection = mysql.connector.connect(**DB_CONFIG)
        self.cursor = self.connection.cursor()
        self.results = {}
    
    def execute_query(self, query_name, query, params=None, iterations=5):
        """クエリを複数回実行して性能を測定"""
        print(f"\n=== {query_name} ===")
        print(f"クエリ: {query}")
        if params:
            print(f"パラメータ: {params}")
        
        execution_times = []
        
        for i in range(iterations):
            start_time = time.time()
            
            try:
                if params:
                    self.cursor.execute(query, params)
                else:
                    self.cursor.execute(query)
                
                # 結果を取得（実際のアプリケーションでは必要）
                results = self.cursor.fetchall()
                
                end_time = time.time()
                execution_time = end_time - start_time
                execution_times.append(execution_time)
                
                print(f"実行 {i+1}: {execution_time:.4f}秒 (結果件数: {len(results)})")
                
            except mysql.connector.Error as err:
                print(f"クエリエラー: {err}")
                return None
        
        # 統計を計算
        avg_time = statistics.mean(execution_times)
        min_time = min(execution_times)
        max_time = max(execution_times)
        std_dev = statistics.stdev(execution_times) if len(execution_times) > 1 else 0
        
        result = {
            'query': query,
            'params': params,
            'iterations': iterations,
            'execution_times': execution_times,
            'avg_time': avg_time,
            'min_time': min_time,
            'max_time': max_time,
            'std_dev': std_dev,
            'result_count': len(results) if 'results' in locals() else 0
        }
        
        self.results[query_name] = result
        
        print(f"平均実行時間: {avg_time:.4f}秒")
        print(f"最小実行時間: {min_time:.4f}秒")
        print(f"最大実行時間: {max_time:.4f}秒")
        print(f"標準偏差: {std_dev:.4f}秒")
        
        return result
    
    def explain_query(self, query, params=None):
        """EXPLAINでクエリプランを分析"""
        print(f"\n=== EXPLAIN分析 ===")
        explain_query = f"EXPLAIN FORMAT=JSON {query}"
        
        try:
            if params:
                self.cursor.execute(explain_query, params)
            else:
                self.cursor.execute(explain_query)
            
            explain_result = self.cursor.fetchone()[0]
            print("EXPLAIN結果:")
            print(explain_result)
            
            return explain_result
            
        except mysql.connector.Error as err:
            print(f"EXPLAINエラー: {err}")
            return None
    
    def get_table_stats(self):
        """テーブル統計情報を取得"""
        print(f"\n=== テーブル統計情報 ===")
        
        tables = ['categories', 'products', 'orders']
        for table in tables:
            self.cursor.execute(f"""
                SELECT 
                    table_name,
                    table_rows,
                    data_length,
                    index_length,
                    (data_length + index_length) as total_size
                FROM information_schema.tables 
                WHERE table_schema = 'ecommerce' 
                AND table_name = '{table}'
            """)
            
            result = self.cursor.fetchone()
            if result:
                print(f"{result[0]}: {result[1]:,} 行, "
                      f"データ: {result[2]/1024/1024:.2f}MB, "
                      f"インデックス: {result[3]/1024/1024:.2f}MB, "
                      f"合計: {result[4]/1024/1024:.2f}MB")
    
    def get_index_info(self):
        """現在のインデックス情報を取得"""
        print(f"\n=== 現在のインデックス情報 ===")
        
        self.cursor.execute("""
            SELECT 
                table_name,
                index_name,
                column_name,
                seq_in_index
            FROM information_schema.statistics 
            WHERE table_schema = 'ecommerce'
            AND index_name != 'PRIMARY'
            ORDER BY table_name, index_name, seq_in_index
        """)
        
        indexes = self.cursor.fetchall()
        if indexes:
            for index in indexes:
                print(f"{index[0]}.{index[1]} ({index[2]})")
        else:
            print("カスタムインデックスは存在しません（PRIMARY KEYのみ）")
    
    def run_performance_tests(self):
        """パフォーマンステストを実行"""
        print("=== パフォーマンステスト開始 ===")
        print(f"開始時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # テーブル統計情報を表示
        self.get_table_stats()
        self.get_index_info()
        
        # テストクエリ1: 商品一覧表示（ページネーション）
        self.execute_query(
            "商品一覧表示（ページネーション）",
            """
            SELECT * FROM products 
            WHERE is_active = TRUE 
            ORDER BY created_at DESC 
            LIMIT 20 OFFSET 0
            """
        )
        
        # テストクエリ2: カテゴリ別商品検索
        self.execute_query(
            "カテゴリ別商品検索",
            """
            SELECT p.*, c.name as category_name 
            FROM products p 
            JOIN categories c ON p.category_id = c.id 
            WHERE c.name = %s 
            AND p.is_active = TRUE
            """,
            ("Electronics",)
        )
        
        # テストクエリ3: 価格帯検索
        self.execute_query(
            "価格帯検索",
            """
            SELECT * FROM products 
            WHERE price BETWEEN %s AND %s 
            AND is_active = TRUE 
            ORDER BY price ASC
            """,
            (1000, 5000)
        )
        
        # テストクエリ4: 人気商品ランキング
        self.execute_query(
            "人気商品ランキング",
            """
            SELECT p.*, SUM(o.quantity) as total_sold 
            FROM products p 
            LEFT JOIN orders o ON p.id = o.product_id 
            WHERE p.is_active = TRUE 
            GROUP BY p.id 
            ORDER BY total_sold DESC 
            LIMIT 10
            """,
            iterations=3  # このクエリは重いので3回のみ
        )
        
        # テストクエリ5: 複雑な検索（複数条件）
        self.execute_query(
            "複雑な検索（複数条件）",
            """
            SELECT p.*, c.name as category_name 
            FROM products p 
            JOIN categories c ON p.category_id = c.id 
            WHERE p.is_active = TRUE 
            AND p.price BETWEEN %s AND %s 
            AND c.name IN (%s, %s, %s)
            ORDER BY p.created_at DESC 
            LIMIT 50
            """,
            (1000, 10000, "Electronics", "Clothing", "Books")
        )
        
        print(f"\n=== パフォーマンステスト完了 ===")
        print(f"終了時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    def generate_report(self):
        """パフォーマンスレポートを生成"""
        print(f"\n" + "="*60)
        print("パフォーマンステスト結果レポート")
        print("="*60)
        
        for query_name, result in self.results.items():
            print(f"\n【{query_name}】")
            print(f"平均実行時間: {result['avg_time']:.4f}秒")
            print(f"最小実行時間: {result['min_time']:.4f}秒")
            print(f"最大実行時間: {result['max_time']:.4f}秒")
            print(f"標準偏差: {result['std_dev']:.4f}秒")
            print(f"結果件数: {result['result_count']:,}件")
            print(f"実行回数: {result['iterations']}回")
        
        # 最も遅いクエリを特定
        slowest_query = max(self.results.items(), key=lambda x: x[1]['avg_time'])
        print(f"\n最も遅いクエリ: {slowest_query[0]} ({slowest_query[1]['avg_time']:.4f}秒)")
        
        return self.results
    
    def close(self):
        """接続を閉じる"""
        if self.connection.is_connected():
            self.cursor.close()
            self.connection.close()

def main():
    tester = PerformanceTester()
    
    try:
        # パフォーマンステストを実行
        tester.run_performance_tests()
        
        # レポートを生成
        results = tester.generate_report()
        
        # 結果をファイルに保存
        with open('performance_results_before.txt', 'w', encoding='utf-8') as f:
            f.write("パフォーマンステスト結果（インデックスなし）\n")
            f.write("="*50 + "\n\n")
            
            for query_name, result in results.items():
                f.write(f"【{query_name}】\n")
                f.write(f"平均実行時間: {result['avg_time']:.4f}秒\n")
                f.write(f"最小実行時間: {result['min_time']:.4f}秒\n")
                f.write(f"最大実行時間: {result['max_time']:.4f}秒\n")
                f.write(f"標準偏差: {result['std_dev']:.4f}秒\n")
                f.write(f"結果件数: {result['result_count']:,}件\n")
                f.write(f"実行回数: {result['iterations']}回\n\n")
        
        print(f"\n結果を performance_results_before.txt に保存しました")
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")
    finally:
        tester.close()

if __name__ == "__main__":
    main()
