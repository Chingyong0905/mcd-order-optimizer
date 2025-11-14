import itertools

# 主餐品項
main_items = [
    ("F00001", "大麥克", "FOOD", 78),
    ("F00002", "雙層牛肉吉事堡", "FOOD", 72),
    ("F00003", "四盎司牛肉堡", "FOOD", 92),
    ("F00004", "雙層四盎司牛肉堡", "FOOD", 132),
    ("F00005", "麥香鷄", "FOOD", 48),
    ("F00006", "雙層麥香鷄", "FOOD", 78),
    ("F00007", "嫩煎鷄腿堡", "FOOD", 83),
    ("F00008", "勁辣鷄腿堡", "FOOD", 78),
    ("F00009", "麥香魚", "FOOD", 52),
    ("D00022", "麥克鷄塊（6塊）", "DESSERT", 68),
    ("D00023", "麥克鷄塊（10塊）", "DESSERT", 109),
]

# 配餐組合：每組是 (品項列表, 配餐加價)
fixed_side_sets = [
    (  # OREO冰炫風 + 薯條（小）
        [("D00018", "OREO冰炫風", "DESSERT", 59), ("D00004", "薯條（小）", "DESSERT", 40)],
        99
    ),
    (  # 雙倍OREO冰炫風 + 薯條（小）
        [("D00020", "雙倍OREO冰炫風", "DESSERT", 65), ("D00004", "薯條（小）", "DESSERT", 40)],
        105
    ),
]

# 飲料
drink_items = [
    ("B00001", "熱紅茶", "BEVERAGE", 38),
    ("B00002", "熱奶茶", "BEVERAGE", 50),
    ("B00003", "冰奶茶", "BEVERAGE", 50),
    ("B00004", "台灣鮮榨柳丁汁", "BEVERAGE", 68),
    ("B00005", "鮮乳", "BEVERAGE", 33),
    ("B00006", "可口可樂（小）", "BEVERAGE", 33),
    ("B00007", "可口可樂（中）", "BEVERAGE", 38),
    ("B00008", "零卡可樂（小）", "BEVERAGE", 33),
    ("B00009", "零卡可樂（中）", "BEVERAGE", 38),
    ("B00010", "雪碧（小）", "BEVERAGE", 33),
    ("B00011", "雪碧（中）", "BEVERAGE", 38),
    ("B00012", "冰檸檬風味紅茶（小）", "BEVERAGE", 33),
    ("B00013", "冰檸檬風味紅茶（中）", "BEVERAGE", 38),
    ("B00014", "冰無糖紅茶（小）", "BEVERAGE", 35),
    ("B00015", "冰無糖紅茶（中）", "BEVERAGE", 43),
    ("B00016", "冰無糖綠茶（小）", "BEVERAGE", 35),
    ("B00017", "冰無糖綠茶（中）", "BEVERAGE", 43),
]
base_drink_price = 38

# 起始編號
combination_index = 882
detail_index = 2462

# 儲存 SQL 語法中的 values 區段
all_comb_values = []
comb_detail_values = []

for main, (sides, side_price), drink in itertools.product(main_items, fixed_side_sets, drink_items):
    m_id, m_name, m_type, m_price = main
    d_id, d_name, d_type, d_price = drink

    # 計算總價格
    price = m_price + side_price + max(0, d_price - base_drink_price)

    # SQL escape 單引號（避免 SQL 錯誤）
    m_name = m_name.replace("'", "''")
    d_name = d_name.replace("'", "''")
    combination_id = f"C{combination_index:05d}"
    combination_detail = f"{m_name}/{'/'.join(side[1] for side in sides)}/{d_name}"
    option_id = "O007"
    all_comb_values.append(f"('{combination_id}', '{combination_detail}', '{option_id}', {price})")

    # 詳細明細（主餐 + 配餐 + 飲料）
    for item in [main] + sides + [drink]:
        item_id, item_name, item_type, _ = item
        item_name = item_name.replace("'", "''")
        detail_id = f"DT{detail_index:05d}"
        comb_detail_values.append(
            f"('{detail_id}', '{combination_id}', '{item_id}', '{item_name}', '{item_type}')"
        )
        detail_index += 1

    combination_index += 1

# 將 values 串接成一段 SQL 指令
all_comb_sql = (
    "INSERT INTO ALL_COMBINATIONS (combination_id, combination_detail, option_id, price) VALUES\n"
    + ",\n".join(all_comb_values) + ";"
)

comb_detail_sql = (
    "INSERT INTO COMBINATIONS_DETAIL (detail_id, combination_id, item_id, item_name, item_type) VALUES\n"
    + ",\n".join(comb_detail_values) + ";"
)

# 寫入 .sql 檔
with open("insert_all_combinations_for_optionD.sql", "w", encoding="utf-8") as f:
    f.write(all_comb_sql)

with open("insert_combinations_detail_for_optionD.sql", "w", encoding="utf-8") as f:
    f.write(comb_detail_sql)

print("✅ 已輸出含 OREO 與雙倍OREO 的組合 SQL 檔案！")
