#!/usr/bin/env python3
"""
改善後のパフォーマンス測定スクリプト
インデックス追加後の性能を測定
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

class PerformanceTesterAfter:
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
    
    def get_index_usage(self):
        """インデックス使用状況を確認"""
        print(f"\n=== インデックス使用状況 ===")
        
        self.cursor.execute("""
            SELECT 
                table_name,
                index_name,
                column_name,
                seq_in_index,
                non_unique
            FROM information_schema.statistics 
            WHERE table_schema = 'ecommerce'
            AND table_name IN ('products', 'orders', 'categories')
            ORDER BY table_name, index_name, seq_in_index
        """)
        
        indexes = self.cursor.fetchall()
        current_table = None
        
        for index in indexes:
            table_name, index_name, column_name, seq_in_index, non_unique = index
            
            if current_table != table_name:
                print(f"\n【{table_name}】")
                current_table = table_name
            
            unique_text = "UNIQUE" if non_unique == 0 else "INDEX"
            print(f"  {index_name} ({unique_text}): {column_name}")
    
    def run_performance_tests(self):
        """パフォーマンステストを実行"""
        print("=== 改善後のパフォーマンステスト開始 ===")
        print(f"開始時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # インデックス使用状況を表示
        self.get_index_usage()
        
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
        
        print(f"\n=== 改善後のパフォーマンステスト完了 ===")
        print(f"終了時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    def generate_comparison_report(self, before_results):
        """改善前後の比較レポートを生成"""
        print(f"\n" + "="*80)
        print("パフォーマンス改善結果レポート")
        print("="*80)
        
        print(f"\n{'クエリ名':<30} {'改善前':<15} {'改善後':<15} {'改善率':<15} {'改善倍率':<10}")
        print("-" * 80)
        
        total_improvement = 0
        query_count = 0
        
        for query_name in before_results.keys():
            if query_name in self.results:
                before_time = before_results[query_name]['avg_time']
                after_time = self.results[query_name]['avg_time']
                
                if before_time > 0:
                    improvement_rate = ((before_time - after_time) / before_time) * 100
                    improvement_ratio = before_time / after_time if after_time > 0 else float('inf')
                    
                    print(f"{query_name:<30} {before_time:.4f}秒{'':<7} {after_time:.4f}秒{'':<7} {improvement_rate:>6.1f}%{'':<6} {improvement_ratio:>6.1f}x")
                    
                    total_improvement += improvement_rate
                    query_count += 1
        
        if query_count > 0:
            average_improvement = total_improvement / query_count
            print("-" * 80)
            print(f"{'平均改善率':<30} {'':<15} {'':<15} {average_improvement:>6.1f}%{'':<6}")
        
        # 最も改善されたクエリを特定
        best_improvement = 0
        best_query = ""
        
        for query_name in before_results.keys():
            if query_name in self.results:
                before_time = before_results[query_name]['avg_time']
                after_time = self.results[query_name]['avg_time']
                
                if before_time > 0 and after_time > 0:
                    improvement_ratio = before_time / after_time
                    if improvement_ratio > best_improvement:
                        best_improvement = improvement_ratio
                        best_query = query_name
        
        if best_query:
            print(f"\n最も改善されたクエリ: {best_query} ({best_improvement:.1f}倍高速化)")
        
        return self.results
    
    def close(self):
        """接続を閉じる"""
        if self.connection.is_connected():
            self.cursor.close()
            self.connection.close()

def load_before_results():
    """改善前の結果を読み込み"""
    try:
        with open('performance_results_before.txt', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 簡単なパース（実際の実装ではより堅牢にする）
        before_results = {}
        lines = content.split('\n')
        
        current_query = None
        for line in lines:
            if line.startswith('【') and line.endswith('】'):
                current_query = line[1:-1]
                before_results[current_query] = {}
            elif current_query and '平均実行時間:' in line:
                time_str = line.split(': ')[1].replace('秒', '')
                before_results[current_query]['avg_time'] = float(time_str)
        
        return before_results
    except FileNotFoundError:
        print("改善前の結果ファイルが見つかりません")
        return {}
    except Exception as e:
        print(f"改善前の結果読み込みエラー: {e}")
        return {}

def main():
    tester = PerformanceTesterAfter()
    
    try:
        # 改善前の結果を読み込み
        before_results = load_before_results()
        
        # パフォーマンステストを実行
        tester.run_performance_tests()
        
        # 比較レポートを生成
        results = tester.generate_comparison_report(before_results)
        
        # 結果をファイルに保存
        with open('performance_results_after.txt', 'w', encoding='utf-8') as f:
            f.write("パフォーマンステスト結果（インデックス追加後）\n")
            f.write("="*50 + "\n\n")
            
            for query_name, result in results.items():
                f.write(f"【{query_name}】\n")
                f.write(f"平均実行時間: {result['avg_time']:.4f}秒\n")
                f.write(f"最小実行時間: {result['min_time']:.4f}秒\n")
                f.write(f"最大実行時間: {result['max_time']:.4f}秒\n")
                f.write(f"標準偏差: {result['std_dev']:.4f}秒\n")
                f.write(f"結果件数: {result['result_count']:,}件\n")
                f.write(f"実行回数: {result['iterations']}回\n\n")
        
        print(f"\n結果を performance_results_after.txt に保存しました")
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")
    finally:
        tester.close()

if __name__ == "__main__":
    main()
