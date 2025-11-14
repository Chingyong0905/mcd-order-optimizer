from pulp import LpProblem, LpVariable, lpSum, LpMinimize, PULP_CBC_CMD
import mysql.connector

# ✅ 取得使用者輸入（目前以固定資料模擬）
def get_required_items_from_user():
    # 必要品項與需求數量（可彈性設定）
    return {
        "F00008": 5,  # 勁辣鷄腿堡
        "B00002": 3,  # 熱奶茶
        "D00016": 2,  # 蛋捲冰淇淋
        "F00003": 1,  # 四盎司牛肉堡
    }


#下一個要做的事，把這個固定的需求表，變成讓使用者輸入品項和數量
# ✅ 建立資料庫連線
def connect_db(config):
    try:
        conn = mysql.connector.connect(**config)
        return conn, conn.cursor(dictionary=True)
    except mysql.connector.Error as err:
        print("資料庫錯誤：", err)
        return None, None

# ✅ 查詢價格與單點總價
def get_item_prices(cursor, required_items):
    # 將 key 值動態轉成 SQL 的字串
    item_ids = "', '".join(required_items.keys())
    cursor.execute(f"SELECT item_id, price FROM ITEMS WHERE item_id IN ('{item_ids}')")
    prices = cursor.fetchall()

    single_total_price = 0
    print("📋 所需品項與單點價格如下：")
    for item in prices:
        item_id = item["item_id"]
        price = item["price"]
        qty = required_items[item_id]
        print(f"- {item_id} x {qty}：單價 {price} 元，小計 {price * qty} 元")
        single_total_price += qty * price

    print(f"\n✅ 單點總價格為：{single_total_price} 元")
    return prices, single_total_price

# ✅ 查詢套餐資料與組合內容
def get_combos_and_items(cursor, item_ids):
    # 將 key 值動態轉成 SQL 的字串
    item_ids_str = "', '".join(item_ids)
    # 動態組合查詢語句
    combo_query = f"""
        SELECT 
            ac.combination_id,
            ac.combination_detail,
            ac.price,
            mo.option_name
        FROM ALL_COMBINATIONS ac
        JOIN MENU_OPTIONS mo ON ac.option_id = mo.option_id
        WHERE ac.combination_id IN (
            SELECT combination_id
            FROM COMBINATIONS_DETAIL
            GROUP BY combination_id
            HAVING SUM(item_id NOT IN ('{item_ids_str}')) = 0
        );
    """
    cursor.execute(combo_query)
    combo_rows = cursor.fetchall()

    # 查詢所有套餐對應的品項（item_id）
    cursor.execute("SELECT combination_id, item_id FROM COMBINATIONS_DETAIL")
    item_rows = cursor.fetchall()

    # 將 item_id 依套餐分組
    combo_items_map = {}
    for row in item_rows:
        cid = row["combination_id"]
        item = row["item_id"]
        if cid not in combo_items_map:
            combo_items_map[cid] = set()
        combo_items_map[cid].add(item)

    # 整理成 combo_data 格式
    combo_data = []
    for row in combo_rows:
        cid = row["combination_id"]
        combo_data.append({
            "combination_id": cid,
            "option_name": row["option_name"],
            "combination_detail": row["combination_detail"],
            "price": row["price"],
            "items": combo_items_map.get(cid, set())
        })
    # 印出結果確認
    #print("✅ combo_data 資料格式如下：")
    #for combo in combo_data:
    #    print(combo)
    return combo_data


def solve_lp(required_items, combo_data):
    # 建立最小化總價的問題
    problem = LpProblem("Optimal_McDonalds_Order", LpMinimize)

    # 為每個套餐建立整數變數
    variables = {
        combo["combination_id"]: LpVariable(f"{combo['option_name']} - {combo['combination_detail']}", 0, None,
                                            cat="Integer")
        for combo in combo_data
    }

    # 設定目標函數：總成本最小
    problem += lpSum(variables[combo["combination_id"]] * combo["price"] for combo in combo_data), "Total_Cost"

    # 對每個需要的品項，設定最少需求數量
    for item_id, required_qty in required_items.items():
        problem += (
            lpSum(variables[combo["combination_id"]] for combo in combo_data if
                  item_id in combo["items"]) >= required_qty,
            f"Require_{item_id}"
        )

    # 解問題
    problem.solve(PULP_CBC_CMD(msg=False))
    # 取出最佳點餐方案
    optimal_order = {
        f"{combo['option_name']} - {combo['combination_detail']}": int(variables[combo["combination_id"]].varValue)
        for combo in combo_data
        if variables[combo["combination_id"]].varValue and variables[combo["combination_id"]].varValue > 0
    }

    return optimal_order, problem.objective.value()


# 輸出結果
def print_result(optimal_order, optimized_price, single_total_price):
    print("✅ 最佳點餐組合如下(絕對滿足所有需求)：")
    for combo, qty in optimal_order.items():
        print(f"- {combo}: {qty} 份")
    print(f"\n💰 最低總價格：{optimized_price} 元")
    print(f"🧮 比起全部單點節省了：{round(single_total_price - optimized_price, 2)} 元")


if __name__ == "__main__":
    required_items = get_required_items_from_user()
    # 資料庫連線資訊

    config = {
        'host': 'localhost',
        'user': 'root',
        'password': 'database12345',
        'database': 'mcd_combo_assistant',
        'charset': 'utf8mb4'
    }

    conn, cursor = connect_db(config)
    if not conn or not cursor:
        exit()

    try:
        prices, single_total_price = get_item_prices(cursor, required_items)
        combo_data = get_combos_and_items(cursor, required_items.keys())
        optimal_order, optimized_price = solve_lp(required_items, combo_data)
        print_result(optimal_order, optimized_price, single_total_price)
    finally:
        cursor.close()
        conn.close()



'''import mysql.connector

# 替換成你的 MySQL 資料庫連線資訊
config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'database12345',
    'database': 'mcd_combo_assistant',
    'charset': 'utf8mb4'
}

query = """
SELECT 
    ac.combination_id,
    ac.combination_detail,
    ac.price,
    mo.option_name
FROM ALL_COMBINATIONS ac
JOIN MENU_OPTIONS mo ON ac.option_id = mo.option_id
WHERE ac.combination_id IN (
    SELECT combination_id
    FROM COMBINATIONS_DETAIL
    GROUP BY combination_id
    HAVING SUM(item_id NOT IN (
        'F00005',  -- 麥香鷄
        'D00004',  -- 薯條（小）
        'D00018',  -- OREO冰炫風
        'B00001',  -- 熱紅茶
        'F00009',  -- 麥香魚
        'D00005'   -- 薯條（中）
    )) = 0
);
"""

try:
    conn = mysql.connector.connect(**config)
    cursor = conn.cursor()
    cursor.execute(query)
    results = cursor.fetchall()

    print("符合條件的套餐：")
    for row in results:
        print(f"ID: {row[0]}, Detail: {row[1]}, Price: {row[2]}, Option: {row[3]}")

except mysql.connector.Error as err:
    print("資料庫錯誤：", err)

finally:
    if cursor:
        cursor.close()
    if conn:
        conn.close()

'''