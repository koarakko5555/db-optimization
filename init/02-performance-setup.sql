-- パフォーマンス測定用の設定

-- スロークエリログを有効化
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 0.1;  -- 0.1秒以上をスロークエリとして記録
SET GLOBAL slow_query_log_file = '/var/log/mysql/slow.log';

-- クエリキャッシュを無効化（正確な測定のため）
SET GLOBAL query_cache_type = OFF;
SET GLOBAL query_cache_size = 0;

-- バッファプールをリセット（正確な測定のため）
-- FLUSH TABLES;
-- RESET QUERY CACHE;

-- 統計情報を更新
ANALYZE TABLE categories;
ANALYZE TABLE products;
ANALYZE TABLE orders;
