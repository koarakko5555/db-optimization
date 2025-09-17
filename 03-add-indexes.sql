-- Phase 3: インデックス最適化
-- 現状分析の結果を基に、適切なインデックスを追加

-- ===========================================
-- 1. 単一インデックス追加
-- ===========================================

-- 商品テーブルの is_active カラム用インデックス
-- 用途: WHERE is_active = TRUE の条件で使用
CREATE INDEX idx_products_is_active ON products(is_active);

-- 商品テーブルの price カラム用インデックス
-- 用途: WHERE price BETWEEN ... の条件で使用
CREATE INDEX idx_products_price ON products(price);

-- 商品テーブルの created_at カラム用インデックス
-- 用途: ORDER BY created_at のソートで使用
CREATE INDEX idx_products_created_at ON products(created_at);

-- 注文テーブルの product_id カラム用インデックス（既存の外部キー制約用）
-- 用途: JOIN や GROUP BY で使用
-- 注意: 既に存在する可能性があるが、明示的に作成
CREATE INDEX idx_orders_product_id ON orders(product_id);

-- ===========================================
-- 2. 複合インデックス追加
-- ===========================================

-- 商品一覧表示用の複合インデックス
-- 用途: WHERE is_active = TRUE ORDER BY created_at DESC
-- カラム順序: フィルタ条件 → ソート条件
CREATE INDEX idx_products_active_created ON products(is_active, created_at);

-- 価格帯検索用の複合インデックス
-- 用途: WHERE is_active = TRUE AND price BETWEEN ... ORDER BY price
-- カラム順序: フィルタ条件 → ソート条件
CREATE INDEX idx_products_active_price ON products(is_active, price);

-- カテゴリ別検索用の複合インデックス
-- 用途: WHERE category_id = ... AND is_active = TRUE
-- カラム順序: 結合条件 → フィルタ条件
CREATE INDEX idx_products_category_active ON products(category_id, is_active);

-- 複雑な検索用の複合インデックス
-- 用途: WHERE is_active = TRUE AND price BETWEEN ... ORDER BY created_at
-- カラム順序: フィルタ条件 → ソート条件
CREATE INDEX idx_products_active_price_created ON products(is_active, price, created_at);

-- ===========================================
-- 3. カバリングインデックス（オプション）
-- ===========================================

-- 商品一覧表示用のカバリングインデックス
-- 用途: SELECT * の代わりに必要なカラムのみをカバー
-- 注意: カラム数が多い場合は慎重に検討
CREATE INDEX idx_products_covering ON products(is_active, created_at, id, name, price, category_id, stock_quantity);

-- ===========================================
-- 4. 統計情報更新
-- ===========================================

-- インデックス追加後に統計情報を更新
ANALYZE TABLE products;
ANALYZE TABLE orders;
ANALYZE TABLE categories;

-- ===========================================
-- 5. インデックス使用状況確認
-- ===========================================

-- 作成されたインデックスを確認
SELECT 
    table_name,
    index_name,
    column_name,
    seq_in_index,
    non_unique
FROM information_schema.statistics 
WHERE table_schema = 'ecommerce'
AND table_name IN ('products', 'orders', 'categories')
ORDER BY table_name, index_name, seq_in_index;
