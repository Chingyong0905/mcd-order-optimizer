import itertools

# 如果未來主餐、沙拉、飲料的價格有調整，可以調整以下的list的價格，然後執行程式碼即可
# 集合1（主餐）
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

# 固定搭配：麥克鷄塊（6塊） + 小薯
fixed_sides = [
    ("D00022", "麥克鷄塊（6塊）", "DESSERT", 68),
    ("D00004", "薯條（小）", "DESSERT", 40),
]

# 集合3（飲料）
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
# 飲料基準價
base_drink_price = 38

# 配餐價邏輯：主餐價格 + 99元 + 飲料補差價
additional_price = 99

# 起始編號
combination_index = 1256
detail_index = 3958

# 儲存 SQL 語法中的 values 區段
all_comb_values = []
comb_detail_values = []

# 建立所有組合
for main, drink in itertools.product(main_items, drink_items):
    m_id, m_name, m_type, m_price = main
    d_id, d_name, d_type, d_price = drink

    # 價格計算邏輯
    price = m_price + additional_price
    price += max(0, d_price - base_drink_price)

    # ALL_COMBINATIONS
    combination_id = f"C{combination_index:05d}"
    combination_detail = f"{m_name}/麥克鷄塊（6塊）/薯條（小）/{d_name}"
    option_id = "O008"
    all_comb_values.append(f"('{combination_id}', '{combination_detail}', '{option_id}', {price})")

    # COMBINATIONS_DETAIL（主餐 + 兩固定配餐 + 飲料）
    for item in [(m_id, m_name, m_type)] + fixed_sides + [(d_id, d_name, d_type)]:
        detail_id = f"DT{detail_index:05d}"
        comb_detail_values.append(f"('{detail_id}', '{combination_id}', '{item[0]}', '{item[1]}', '{item[2]}')")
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
with open("insert_all_combinations_for_optionE.sql", "w", encoding="utf-8") as f:
    f.write(all_comb_sql)

with open("insert_combinations_detail_for_optionE.sql", "w", encoding="utf-8") as f:
    f.write(comb_detail_sql)

print("✅ 已輸出 insert_all_combinations.sql 和 insert_combinations_detail.sql！")
