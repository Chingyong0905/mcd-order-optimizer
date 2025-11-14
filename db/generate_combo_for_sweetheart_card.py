import itertools

# A 表單：購買品項
a_items = [
    ("B00003", "冰奶茶", "BEVERAGE", 50),
    ("B00007", "可口可樂（中）", "BEVERAGE", 38),
    ("B00009", "零卡可樂（中）", "BEVERAGE", 38),
    ("B00011", "雪碧（中）", "BEVERAGE", 38),
    ("B00015", "冰無糖紅茶（中）", "BEVERAGE", 43),
    ("B00017", "冰無糖綠茶（中）", "BEVERAGE", 43),
    ("B00013", "冰檸檬風味紅茶（中）", "BEVERAGE", 38),
    ("D00021", "麥克鷄塊（4塊）", "DESSERT", 48),
    ("D00022", "麥克鷄塊（6塊）", "DESSERT", 68),
    ("D00023", "麥克鷄塊（10塊）", "DESSERT", 109),
    ("D00006", "薯條（大）", "DESSERT", 66),
    ("D00015", "玉米湯（大）", "DESSERT", 55),
    ("D00018", "OREO冰炫風", "DESSERT", 59),
    ("D00020", "雙倍OREO冰炫風", "DESSERT", 65),
]

# B 表單：贈送品項
b_items = [
    ("B00007", "可口可樂（中）", "BEVERAGE", 38),
    ("B00009", "零卡可樂（中）", "BEVERAGE", 38),
    ("B00011", "雪碧（中）", "BEVERAGE", 38),
    ("B00015", "冰無糖紅茶（中）", "BEVERAGE", 43),
    ("B00017", "冰無糖綠茶（中）", "BEVERAGE", 43),
    ("B00013", "冰檸檬風味紅茶（中）", "BEVERAGE", 38),
    ("D00016", "蛋捲冰淇淋", "DESSERT", 18),
    ("D00004", "薯條（小）", "DESSERT", 40),
    ("B00001", "熱紅茶", "BEVERAGE", 38),
    ("B00002", "熱奶茶", "BEVERAGE", 50),
]

# option_id
option_id = "O009"

# 起始 ID
combination_index = 1443
detail_index = 4706

# 儲存 SQL
all_comb_values = []
comb_detail_values = []

# 組合邏輯
for a_item, b_item in itertools.product(a_items, b_items):
    a_id, a_name, a_type, a_price = a_item
    b_id, b_name, b_type, _ = b_item

    # SQL escape
    a_name = a_name.replace("'", "''")
    b_name = b_name.replace("'", "''")

    # 主檔
    combination_id = f"C{combination_index:05d}"
    combination_detail = f"{a_name}/{b_name}"
    all_comb_values.append(f"('{combination_id}', '{combination_detail}', '{option_id}', {a_price})")

    # 明細：兩筆
    for item in [a_item, b_item]:
        item_id, item_name, item_type, _ = item
        item_name = item_name.replace("'", "''")
        detail_id = f"DT{detail_index:05d}"
        comb_detail_values.append(
            f"('{detail_id}', '{combination_id}', '{item_id}', '{item_name}', '{item_type}')"
        )
        detail_index += 1

    combination_index += 1

# 組合 SQL 語法
all_comb_sql = (
    "INSERT INTO ALL_COMBINATIONS (combination_id, combination_detail, option_id, price) VALUES\n"
    + ",\n".join(all_comb_values) + ";"
)

comb_detail_sql = (
    "INSERT INTO COMBINATIONS_DETAIL (detail_id, combination_id, item_id, item_name, item_type) VALUES\n"
    + ",\n".join(comb_detail_values) + ";"
)

# 寫入檔案
with open("insert_all_combinations_for_sweetheart_card.sql", "w", encoding="utf-8") as f:
    f.write(all_comb_sql)

with open("insert_combinations_detail_for_sweetheart_card.sql", "w", encoding="utf-8") as f:
    f.write(comb_detail_sql)

print("✅ 已產生甜心卡組合 SQL：共", combination_index - 1443, "筆套餐！")
