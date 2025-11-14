from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from test3 import (
    fetch_item_prices, fetch_strict_combos, fetch_flexible_combos,
    build_ilp_strict, build_ilp_with_substitutes,
    connect_to_db, get_substitute_groups,
    get_item_name_map, solve_and_display
)
from pulp import PULP_CBC_CMD

app = Flask(__name__)
CORS(app)  # 允許所有來源請求

@app.route("/", methods=["GET"])
def index_page():
    return "Backend is running. Please access the frontend via Vite."

@app.route("/optimize", methods=["POST"])
def optimize():
    try:
        # 從前端取得 JSON 參數
        data = request.json
        required_items = data.get("required_items")
        must_have_items = data.get("must_have_items", {})
        include_sweetheart = data.get("include_sweetheart", True)

        if not required_items:
            return jsonify({"error": "Missing required_items"}), 400

        # 🛠 資料庫連線設定
        config = {
            'host': 'localhost',
            'user': 'root',
            'password': 'database12345',
            'database': 'mcd_combo_assistant',
            'charset': 'utf8mb4'
        }

        conn, cursor = connect_to_db(config)
        if not conn or not cursor:
            return jsonify({"error": "資料庫連線失敗"}), 500

        # 📋 預先查詢輔助資訊
        item_name_map = get_item_name_map(cursor)
        substitute_groups = get_substitute_groups()
        single_total_price = fetch_item_prices(cursor, required_items, item_name_map)

        # 🎯 完全符合模式
        combo_data_1 = fetch_strict_combos(cursor, required_items, include_sweetheart)
        prob1, vars1 = build_ilp_strict(required_items, combo_data_1)
        prob1.solve(PULP_CBC_CMD(msg=False))
        solution1 = {
            f"{c['option_name']} - {c['combination_detail']}": int(vars1[c["combination_id"]].varValue)
            for c in combo_data_1
            if vars1[c["combination_id"]].varValue and vars1[c["combination_id"]].varValue > 0
        }
        strict_diff = solve_and_display(prob1, combo_data_1, vars1, single_total_price, item_name_map, required_items, substitute_groups)

        # 🔄 替代群模式
        combo_data_2 = fetch_flexible_combos(cursor, required_items, substitute_groups, include_sweetheart, must_have_items)
        prob2, vars2 = build_ilp_with_substitutes(required_items, combo_data_2, substitute_groups, single_total_price, must_have_items)
        prob2.solve(PULP_CBC_CMD(msg=False))
        solution2 = {
            f"{c['option_name']} - {c['combination_detail']}": int(vars2[c["combination_id"]].varValue)
            for c in combo_data_2
            if vars2[c["combination_id"]].varValue and vars2[c["combination_id"]].varValue > 0
        }
        flexible_diff = solve_and_display(prob2, combo_data_2, vars2, single_total_price, item_name_map, required_items, substitute_groups)

        cursor.close()
        conn.close()

        # 📦 回傳完整結果
        return jsonify({
            "original_price": single_total_price,
            "strict_solution": solution1,
            "strict_price": prob1.objective.value(),
            "strict_diff": strict_diff,
            "flexible_solution": solution2,
            "flexible_price": prob2.objective.value(),
            "flexible_diff": flexible_diff,
            "item_name_map": item_name_map,  # ← 加上這一行
            "savings_prob1": round(single_total_price - prob1.objective.value(), 2),
            "savings_prob2": round(single_total_price - prob2.objective.value(), 2)
        })




    except Exception as e:
        import traceback
        traceback.print_exc()   # 印出完整錯誤行號!!!!
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
