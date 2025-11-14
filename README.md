# 解饞計劃：麥當勞點餐最佳化系統

本專案透過 Flask + PuLP + MySQL 進行麥當勞套餐組合最佳化，並使用 Vite
前端提供互動介面。
![demo](images/demo.png)
---

## 1. 專案結構

```
解饞計劃/
└── code/
    ├── README.md
    ├── app.py                # Flask API 入口
    ├── test3.py              # 後端主要邏輯
    ├── db/                   # 資料庫相關檔案
    ├── schema/               # 資料庫結構與 SQL（若無使用可移除）
    ├── models/               # 其他模組（若有）
    ├── templates/            # Flask 模板（測試用，可刪除）
    ├── frontend/             # 前端 (Vite)
    ├── requirements.txt
    └── env.yml
```
    
說明：

- 後端主要邏輯目前在 `test3.py`，是由於本人先前測試後忘了轉回main.py。
- 之後建議把`test3.py`内容copy到 `main.py`，並將 `app.py` 的 import 指向 `main.py`。
- 前端程式碼位於同一層的 `frontend/` 目錄。
------------------------------------------------------------------------
## 2. 建立資料庫（MySQL）
本專案預設使用 MySQL，資料庫名稱為：
``` 
mcd_combo_assistant
```

### 2.1 建立資料庫

請先啟動 MySQL，使用具有建立資料庫權限的帳號執行：

``` sql
CREATE DATABASE mcd_combo_assistant
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```
### 2.2 匯入資料表與資料

所有 SQL 檔案皆放置於：

```
code/db/
```

使用 MySQL Workbench 依序執行以下各 SQL 檔：
1) 建立資料表

```pgsql
schema.sql
```
2) 匯入品項與選項

```pgsql
insert_item.sql
insert_menu_options.sql
```

3) 匯入 ALL_COMBINATIONS（各套餐選項的所有組合）

```pgsql
insert_all_combinations_for_optionA.sql
insert_all_combinations_for_optionB.sql
insert_all_combinations_for_optionC.sql
insert_all_combinations_for_optionD.sql
insert_all_combinations_for_optionE.sql
insert_all_combinations_for_sweetheart_card.sql
```

4) 匯入 COMBINATIONS_DETAIL（各組合包含哪些品項）

```pgsql
insert_combinations_detail_for_optionA.sql
insert_combinations_detail_for_optionB.sql
insert_combinations_detail_for_optionC.sql
insert_combinations_detail_for_optionD.sql
insert_combinations_detail_for_optionE.sql
insert_combinations_detail_for_sweetheart_card.sql
```

供參，以上```INSERT```語法執行結束後，各資料表的筆數應為：
- ITEMS: 49筆
- MENU_OPTIONS: 9筆
- ALL_COMBINATIONS: 1582筆
- COMBINATIONS_DETAIL: 4985筆


## 2.3 修改程式中的資料庫連線設定

`code/app.py` 中的連線設定如下：

```python
config = {
    'host': 'localhost',
    'user': 'root',
    'password': '你的密碼',
    'database': 'mcd_combo_assistant',
    'charset': 'utf8mb4'
}
```

請依照你的環境修改：

- `user`：MySQL 使用者名稱  
- `password`：密碼  
- `database`：需為 `mcd_combo_assistant`  
- `host`：若資料庫不在本機，請改為對應主機 IP  

---

## 3. 建立 Conda 環境
### 方法一：使用 env.yml 建立 conda 環境
``` bash
cd code
conda env create -f env.yml
conda activate mcd_env
pip install -r requirements.txt
```

### 方法二：手動建立 conda 環境再用 pip 安裝套件



``` bash
cd code
conda create -n mcd_env python=3.8
conda activate mcd_env
pip install -r requirements.txt
```

------------------------------------------------------------------------

## 4. 啟動後端 API

``` bash
cd code
python app.py
```

後端預設運行於：

    http://127.0.0.1:5000/

------------------------------------------------------------------------

## 5. 安裝並啟動前端（Vite）

``` bash
cd frontend
npm install (若未安裝)
npm run dev
```

前端預設運行於：

    http://localhost:5173/

------------------------------------------------------------------------

## 6. 使用方式

1.  啟動後端（Flask）
2.  啟動前端（Vite）
3.  開啟瀏覽器前往：

    http://localhost:5173/

即可開始使用點餐最佳化功能。

------------------------------------------------------------------------

## 7. 主要說明

-   `test3.py` 包含所有最佳化邏輯（套餐查詢、替代品邏輯、ILP
    建置、差異分析）。
-   `app.py` 負責 API 路由與前端溝通。
-   可依照內 SQL 語法建立 MySQL 資料庫與資料表。
