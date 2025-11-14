# -*- coding: utf-8 -*-
from pulp import LpProblem, LpVariable, lpSum, LpMinimize, PULP_CBC_CMD
import mysql.connector
from collections import defaultdict

# 使用者輸入品項與數量
def get_required_items_from_user():
    return {
        # 測試而已，這裏可以隨意改，模擬使用者的輸入要吃的東西
        "B00007": 2,
        "D00005": 1,
        "F00001": 2,
    }

# 替代群定義（可以自定義，主要就是同性質的食物就可以擺在同一個替代群）
def get_substitute_groups():
    return [
        {"D00004", "D00005", "D00006"},
        {"D00018", "D00020", "D00016", "D00017"},
        {"D00007", "D00008", "D00009", "D00010", "D00021", "D00022", "D00023"},
        {"D00014", "D00015", "D00011", "D00012", "D00013"},
    ]

# 使用者指定「有幾份是一定要吃到、不能被替代」的品項
def get_items_user_must_have():
    return {
        # 隨時可以備注掉，測試用，用以觀察系統是否可以保留這裏所宣告的食物（不要被替代）
        #"D00023": 1,  # 至少要有1份麥克鷄塊（10塊）
    }

# 資料庫連線
def connect_to_db(config):
    try:
        conn = mysql.connector.connect(**config)
        return conn, conn.cursor(dictionary=True)
    except mysql.connector.Error as err:
        print("資料庫錯誤：", err)
        return None, None

# 取得品項名稱對照表
def get_item_name_map(cursor):
    cursor.execute("SELECT item_id, item_name FROM ITEMS")
    return {row['item_id']: row['item_name'] for row in cursor.fetchall()}

# 查詢價格
def fetch_item_prices(cursor, required_items, item_name_map):
    item_ids_str = ", ".join(f"'{i}'" for i in required_items.keys())
    cursor.execute(f"SELECT item_id, price FROM ITEMS WHERE item_id IN ({item_ids_str})")
    prices = cursor.fetchall()

    single_total_price = 0
    print("\n📋 所需品項與單點價格如下：")
    for item in prices:
        qty = required_items[item["item_id"]]
        subtotal = qty * item["price"]
        name = item_name_map.get(item["item_id"], "未知品項")
        print(f"- {item['item_id']} ({name}) x {qty}：單價 {item['price']} 元，小計 {subtotal} 元")
        single_total_price += subtotal
    print(f"\n✅ 單點總價格為：{single_total_price} 元")
    return single_total_price

# 查詢完全符合需求的套餐
def fetch_strict_combos(cursor, required_items, include_sweetheart):
    item_ids_str = ", ".join(f"'{i}'" for i in required_items.keys())
    exclude_clause = "" if include_sweetheart else "AND ac.option_id != 'O009'"
    sql = f"""
        SELECT ac.combination_id, ac.combination_detail, ac.price, mo.option_name
        FROM ALL_COMBINATIONS ac
        JOIN MENU_OPTIONS mo ON ac.option_id = mo.option_id
        WHERE ac.combination_id IN (
            SELECT combination_id FROM COMBINATIONS_DETAIL
            GROUP BY combination_id
            HAVING SUM(item_id NOT IN ({item_ids_str})) = 0
        )
        {exclude_clause}
    """
    cursor.execute(sql)
    combos = cursor.fetchall()
    cursor.execute("SELECT combination_id, item_id FROM COMBINATIONS_DETAIL")
    items = cursor.fetchall()

    combo_map = defaultdict(set)
    for row in items:
        combo_map[row["combination_id"]].add(row["item_id"])

    return [{
        "combination_id": row["combination_id"],
        "option_name": row["option_name"],
        "combination_detail": row["combination_detail"],
        "price": row["price"],
        "items": combo_map[row["combination_id"]]
    } for row in combos]

# 查詢允許替代品的套餐
def fetch_flexible_combos(cursor, required_items, substitute_groups, include_sweetheart, must_have_items):
    # 過濾掉包含「不可被替代品項」的替代群
    filtered_groups = [
        group for group in substitute_groups if group.isdisjoint(set(must_have_items.keys()))
    ]

    item_to_group = {item: group for group in filtered_groups for item in group}
    seen = set()
    groups = []
    for item in required_items:
        group = tuple(sorted(item_to_group.get(item, {item})))
        if group not in seen:
            groups.append(set(group))
            seen.add(group)

    exists_sql = []
    for group in groups:
        ids = ", ".join(f"'{i}'" for i in group)
        exists_sql.append(f"""
        EXISTS (
            SELECT 1 FROM COMBINATIONS_DETAIL cd
            WHERE cd.combination_id = ac.combination_id AND cd.item_id IN ({ids})
        )
        """.strip())

    where_clause = "(\n  " + "\n  OR ".join(exists_sql) + "\n)"
    option_clause = "" if include_sweetheart else "AND ac.option_id != 'O009'"

    final_sql = f"""
    SELECT ac.combination_id, ac.combination_detail, ac.price, mo.option_name
    FROM ALL_COMBINATIONS ac
    JOIN MENU_OPTIONS mo ON ac.option_id = mo.option_id
    WHERE ac.option_id != 'O001'
    {option_clause}
      AND {where_clause};
    """


    cursor.execute(final_sql)
    combos = cursor.fetchall()
    cursor.execute("SELECT combination_id, item_id FROM COMBINATIONS_DETAIL")
    items = cursor.fetchall()

    combo_map = defaultdict(set)
    for row in items:
        combo_map[row["combination_id"]].add(row["item_id"])

    # Debug專用：建議開，可以印出所有系統篩選出來后的候選combo
    #print("\n Debug: fetch_flexible_combos 抓到的組合如下：")
    #for c in combos:
    #    print(f"{c['combination_id']}: {c['option_name']} - {c['combination_detail']} (${c['price']})")

    return [{
        "combination_id": row["combination_id"],
        "option_name": row["option_name"],
        "combination_detail": row["combination_detail"],
        "price": row["price"],
        "items": combo_map[row["combination_id"]]
    } for row in combos]



# ILP 模型（實現功能一：完全符合）
def build_ilp_strict(required_items, combo_data):
    problem = LpProblem("Strict_Mode", LpMinimize)
    vars = {
        c["combination_id"]: LpVariable(f"{c['option_name']} - {c['combination_detail']}", 0, None, cat='Integer')
        for c in combo_data
    }
    problem += lpSum(vars[c["combination_id"]] * c["price"] for c in combo_data), "Total_Cost"
    for item_id, qty in required_items.items():
        problem += (
            lpSum(vars[c["combination_id"]] for c in combo_data if item_id in c["items"]) >= qty,
            f"Require_{item_id}"
        )
    return problem, vars

# ILP 模型（實現功能二：允許替代）
def build_ilp_with_substitutes(required_items, combo_data, substitute_groups, total_price, must_have_items):
    problem = LpProblem("Flexible_Mode", LpMinimize)
    vars = {
        c["combination_id"]: LpVariable(f"{c['option_name']} - {c['combination_detail']}", 0, None, cat='Integer')
        for c in combo_data
    }

    # 目標式
    problem += lpSum(vars[c["combination_id"]] * c["price"] for c in combo_data), "Total_Cost"
    #print(total_price)
    #我一開始是把條件設置爲<= total_price，但不知道爲什麽有時候有bug，比如某個total_price爲條件的時候就不會順利得到解
    #所以我乾脆設置爲<= total_price*10，讓運算在比較寬鬆的價格限制下運行，好像比較少bug，希望啦
    #problem += lpSum(vars[c["combination_id"]] * c["price"] for c in combo_data) <= total_price*10, "TotalPriceConstraint"

    # 替代群滿足條件
    item_to_group = {i: frozenset(g) for g in substitute_groups for i in g}
    grouped_req = defaultdict(int)
    for i, q in required_items.items():
        group = item_to_group.get(i, frozenset([i]))
        grouped_req[group] += q

    for group, qty in grouped_req.items():
        problem += (
            lpSum(vars[c["combination_id"]] for c in combo_data if not group.isdisjoint(c["items"])) >= qty,
            f"RequireGroup_{'_'.join(sorted(group))}"
        )

    # 必須出現的原始品項（不可替代）
    for item_id, qty in must_have_items.items():
        problem += (
            lpSum(vars[c["combination_id"]] for c in combo_data if item_id in c["items"]) >= qty,
            f"MustHave_{item_id}"
        )

    return problem, vars


# 解題與輸出，並比較差異
def solve_and_display(problem, combo_data, variables, single_total_price, item_name_map, required_items, substitute_groups):
    problem.solve(PULP_CBC_CMD(msg=False))

    #print("\n🔍 原始變數最佳解（含0與非0）：")
    #for c in combo_data:
    #    val = variables[c["combination_id"]].varValue
    #    print(f"- {c['option_name']} - {c['combination_detail']} : {val}")

    group_lookup = {item: group for group in substitute_groups for item in group}

    optimal = {
        f"{c['option_name']} - {c['combination_detail']}": int(variables[c["combination_id"]].varValue)
        for c in combo_data
        if variables[c["combination_id"]].varValue and variables[c["combination_id"]].varValue > 0
    }

    print("\n✅ 最佳點餐組合如下：")
    for combo, qty in optimal.items():
        print(f"- {combo}: {qty} 份")

    cost = problem.objective.value()
    print(f"\n💰 最低總價格：{cost} 元")
    print(f"🧮 節省金額：{round(single_total_price - cost, 2)} 元")

    print("\n📦 最佳組合涵蓋品項：")
    optimized_items = defaultdict(int)
    for c in combo_data:
        key = f"{c['option_name']} - {c['combination_detail']}"
        if key in optimal:
            for item in c["items"]:
                optimized_items[item] += optimal[key]
    for item_id, qty in optimized_items.items():
        name = item_name_map.get(item_id, "未知品項")
        print(f"- {item_id} {name} x {qty}")

    print("\n📋 使用者所需品項：")
    for item_id, qty in required_items.items():
        name = item_name_map.get(item_id, "未知品項")
        print(f"- {item_id} {name} x {qty}")
    print("\n🔍 差異比較流程（while版 + debug）")
    unchanged = []
    replaced = []
    extra = []
    replaced_set = set()

    user_left = required_items.copy()
    optimized_left = optimized_items.copy()

    for item_id in list(user_left.keys()):
        while user_left[item_id] > 0:
            opt_qty = optimized_left.get(item_id, 0)
            user_qty = user_left[item_id]

#            print(f"\n🟡 處理品項：{item_id}")
#            print(f"🔸 使用者剩餘需求 user_qty = {user_qty}")
#            print(f"🔸 最佳解可用 opt_qty = {opt_qty}")

            if opt_qty > 0:
                used = min(user_qty, opt_qty)
                user_left[item_id] -= used
                optimized_left[item_id] -= used
                unchanged.append((item_id, used))
#                print(f"✅ 使用原品項滿足 {used} 份，剩餘 {user_left[item_id]}")
            else:
#                print(f"🔁 嘗試替代品")
                group = group_lookup.get(item_id, {item_id})
                found_sub = False
                for alt in group:
                    if alt == item_id:
                        continue
                    alt_qty = optimized_left.get(alt, 0)
                    if alt_qty > 0:
                        used = min(user_left[item_id], alt_qty)
                        user_left[item_id] -= used
                        optimized_left[alt] -= used
                        replaced.append((item_id, alt, used))
                        replaced_set.add(alt)
#                        print(f"  🔁 使用替代品 {alt} 滿足 {used} 份，剩餘 {user_left[item_id]}")
                        found_sub = True
                        break
                if not found_sub:
#                    print(f"❌ 無法滿足品項 {item_id}，剩餘 {user_left[item_id]}")
                    replaced.append((item_id, None, user_left[item_id], 0))
                    break  # 無法繼續補，跳出 while
#    print("\n🔍 掃描最佳解中額外給出的品項（包含超出需求的部分）：")
    for item_id, qty in optimized_left.items():
        if qty > 0:
            name = item_name_map.get(item_id, "未知品項")
#            print(f"➕ 額外獲得：{item_id} ({name}) 數量 {qty}")
            extra.append((item_id, qty))

    # 輸出結果報表
    print("\n📋 使用者所需品項：")
    for item_id, qty in required_items.items():
        name = item_name_map.get(item_id, "未知品項")
        print(f"- {item_id} {name} x {qty}")

    print("\n📦 最佳組合涵蓋品項（總量）：")
    for item_id, qty in optimized_items.items():
        if qty > 0:
            name = item_name_map.get(item_id, "未知品項")
            print(f"- {item_id} {name} x {qty}")

    print("\n✔️ 保持不變品項：")
    for item_id, qty in unchanged:
        name = item_name_map.get(item_id, "未知品項")
        print(f"✔️ {item_id} ({name}) x {qty}")

    print("\n🔁 替代或未滿足品項：")
    for entry in replaced:
        if len(entry) == 4:
            src, tgt, user_qty, actual = entry
            name = item_name_map.get(src, "未知品項")
            print(f"❌ 無法滿足：{src} ({name}) 剩餘 {user_qty}")
        else:
            src, tgt, used = entry
            src_name = item_name_map.get(src, "未知品項")
            tgt_name = item_name_map.get(tgt, "未知品項")
            print(f"🔁 替代：{src} ({src_name}) → {tgt} ({tgt_name}) x {used}")


    print("\n➕ 額外獲得品項：")
    for item_id, qty in extra:
        name = item_name_map.get(item_id, "未知品項")
        print(f"➕ {item_id} ({name}) x {qty}")

    return {
        "unchanged": unchanged,
        "replaced": replaced,
        "extra": extra
    }

# 主程式
if __name__ == "__main__":
    has_sweetheart_card = True
    required_items = get_required_items_from_user()
    substitute_groups = get_substitute_groups()
    config = {
        'host': 'localhost',
        'user': 'root',
        'password': 'database12345',
        'database': 'mcd_combo_assistant',
        'charset': 'utf8mb4'
    }
    conn, cursor = connect_to_db(config)
    try:
        item_name_map = get_item_name_map(cursor)
        total_price = fetch_item_prices(cursor, required_items, item_name_map)

        print("\n🎯【功能一】完全符合需求的最佳組合（不使用替代群）")
        combos_1 = fetch_strict_combos(cursor, required_items, has_sweetheart_card)
        problem_1, vars_1 = build_ilp_strict(required_items, combos_1)
        solve_and_display(problem_1, combos_1, vars_1, total_price, item_name_map, required_items, substitute_groups)

        print("\n🔄【功能二】允許替代群的進階最佳化組合")
        must_have_items = get_items_user_must_have()
        combos_2 = fetch_flexible_combos(cursor, required_items, substitute_groups, has_sweetheart_card,
                                         must_have_items)
        problem_2, vars_2 = build_ilp_with_substitutes(required_items, combos_2, substitute_groups, total_price,
                                                       must_have_items)
        solve_and_display(problem_2, combos_2, vars_2, total_price, item_name_map, required_items, substitute_groups)
    finally:
        if cursor: cursor.close()
        if conn: conn.close()
