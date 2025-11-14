# 🍔 FOOD_ITEM_TYPES 建表與匯入資料語法紀錄

## 📌 建立資料表語法

```sql
CREATE TABLE IF NOT EXISTS FOOD_ITEM_TYPES (
    f_item_id TEXT PRIMARY KEY,
    f_item_name TEXT NOT NULL,
    price INTEGER NOT NULL
);

INSERT INTO FOOD_ITEM_TYPES (f_item_id, f_item_name, price) VALUES 
('F1', '大麥克', 81),
('F2', '雙層牛肉吉事堡', 75),
('F3', '四盎司牛肉堡', 95),
('F4', '雙層四盎司牛肉堡', 135),
('F5', '麥香鷄', 48),
('F6', '雙層麥香鷄', 81),
('F7', '嫩煎鷄腿堡', 86),
('F8', '勁辣鷄腿堡', 81),
('F9', '麥香魚', 52);

f_item_id 為主鍵，避免重複資料
price 單位為新台幣元（整數）
未來若有新品加入，可再補充 INSERT 語句於本區