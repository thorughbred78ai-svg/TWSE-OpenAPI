# API 與介面盤點 / Interface inventory

> 依實際程式碼盤點（`build.py`、`twse_data_audit.py`、`.github/workflows/twse-api-dashboard.yml`）。未列出的介面即不存在，請勿假設。

## 總覽 / Summary

| 介面類型 | 是否提供 | 說明 |
|---|---|---|
| HTTP API（本專案提供） | **否** | 無伺服器、無 endpoint；產物為靜態網站 |
| CLI | 是 | `python3 build.py`、`python3 twse_data_audit.py`，皆無參數、無環境變數 |
| Python 函式 | 是（同 repo 內 import） | `build.py` 的 `fetch_data/fetch_all/fetch_chart_history/generate_html/main`；無套件封裝、無版本保證 |
| 上游 HTTP 呼叫 | 是（消費端） | TWSE OpenAPI 6 端點＋MOPS 歷史月營收頁＋TWSE rwd 月底快照；免 API key |
| 靜態資料產物 | 是 | `public/index.html`、`public/data.json`、`public/favicon.svg`；核對報告 JSON／CSV |

## 上游端點（build.py `ENDPOINTS`）/ Upstream endpoints

Base URL：`https://openapi.twse.com.tw/v1`，以 `urllib` GET、timeout 30 秒、User-Agent `TWSE-Dashboard/1.0`。

| tab_id | 端點路徑 | 頁籤 | 內容 |
|---|---|---|---|
| `mi_index` | `exchangeReport/MI_INDEX` | 大盤統計資訊 | 每日大盤成交統計、漲跌家數 |
| `stock_day` | `exchangeReport/STOCK_DAY_ALL` | 上市個股日成交資訊 | 全部上市股票開高低收、成交股數、成交金額 |
| `bwibbu` | `exchangeReport/BWIBBU_ALL` | 上市個股本益比殖利率 | 本益比、殖利率、股價淨值比 |
| `revenue` | `opendata/t187ap05_L` | 上市公司每月營業收入 | 當月／上月／去年同月營收與增減百分比 |
| `dividend` | `opendata/t187ap45_L` | 上市公司股利分派情形 | 現金／股票股利、除權息與股東會日期 |
| `company` | `opendata/t187ap03_L` | 上市公司基本資料 | 公司全名、產業別、統一編號、資本額、成立日期等 |

上游回傳欄位原樣保留（中英文欄名依官方回傳為準），本專案不改名、不保證欄位集合不變。

### 近 12 個月趨勢（`fetch_chart_history(all_data, months=12)`）

- MOPS 月營收彙總頁：`https://mopsov.twse.com.tw/nas/t21/sii/t21sc03_{民國年}_{月}_{0|1}.html`（0 國內、1 外國企業），以標準函式庫 HTML parser 擷取，依公司基本資料對應產業別彙總年增率。
- TWSE 月底成交快照：`https://www.twse.com.tw/rwd/zh/afterTrading/MI_INDEX?date=YYYYMMDD&type=ALLBUT0999&response=json`，自月底往前最多找 8 天內最近交易日，依產業彙總成交金額占比。
- 任一月份失敗直接略過（不造值）；回傳 `{revenue_yoy_overall, revenue_yoy_by_industry, turnover_share_overall, turnover_share_by_industry}`，其中 `turnover_share_overall` 目前固定為空陣列。

## CLI 與函式 / CLI & functions

### `python3 build.py`

無參數。流程：`fetch_all()` 抓 6 端點 → `fetch_chart_history()` → `generate_html()` → 寫出 `public/` 三產物 → 印出總記錄數、異常端點數、HTML 大小與路徑。個別端點失敗不中斷建置（見錯誤格式）。

- `fetch_data(endpoint_id) -> list | {"error": str, "url": str}`：空內容、HTTP 錯誤、URL 錯誤、JSON 解析失敗皆回傳 error dict，不拋例外。
- `fetch_all() -> {tab_id: {**endpoint 設定, "data": ..., "count": int, "has_error": bool}}`；`count` 僅在 data 為 list 時計數，否則 0。
- `generate_html(all_data, chart_history=None) -> str`：產生含內嵌資料的完整 HTML（搜尋、排序、產業篩選皆前端執行；字型自 Google Fonts 載入）。

### `python3 twse_data_audit.py`

無參數，需連線官方 API。抓 5 個端點（`stock_day`、`valuation`=BWIBBU_ALL、`company`、`revenue`、`market`=MI_INDEX；不含股利），輸出至腳本所在目錄：

- `twse_validation_report.json`：`generated_at_utc`、各來源 `sources{url,row_count,error}`、`errors`、`date_fields_found`、`same_trading_date_check`（PASS／PARTIAL_PASS／MISMATCH／CHECK_REQUIRED 與說明）、`reconciliation_checks`（產業加總與原始加總勾稽）、`market_summary`（筆數、成交金額／股數合計與有效／缺漏筆數、平均本益比／殖利率、漲跌家數、產業對應覆蓋率等）、`industry_summary`、`validation_notes`。
- `twse_industry_validation.csv`：UTF-8 BOM，逐產業列公司家數、成交筆數、金額／股數合計、漲跌家數、平均本益比／殖利率、營收合計等 17 欄。
- 結束時印出摘要 JSON；若任一端點抓取失敗，報告仍寫出，但程序以錯誤訊息結束（非零 exit）。

數值解析容錯：去除逗號／百分比／空白，括號表示負數，`N/A`、`-`、`除權息` 等視為缺值；平均本益比僅計 0<PE<1000，殖利率僅計 0–100。欄位以多組中英文候選名比對（如 `公司代號`/`Code`、`成交金額`/`TradeValue`），實際欄名以上游回傳為準。

## 產物格式 / Output formats

`public/data.json`：以 tab_id 為鍵，每值含端點設定（`id, tab_id, title, icon, color, desc, category`）＋`data`（上游原始資料或 error dict）、`count`、`has_error`。`public/index.html` 內嵌同一份資料與趨勢資料，可離線開啟（字型需連網，失敗不影響資料）。

## 部署介面 / Deployment

`.github/workflows/twse-api-dashboard.yml`：每日 UTC 06:00 排程、push `main`/`master`、手動 `workflow_dispatch`；Python 3.11 執行 `python build.py`，以 `peaceiris/actions-gh-pages@v4` 部署 `public/` 至 `gh-pages` 分支（僅 main/master）。使用 GitHub 內建 token，無自訂 secrets。

## 限制 / Limits

每日批次快照、非即時行情；上游欄位／更新時點變動可能使頁籤異常或日期不一致（核對工具的日期交集檢查即為此設）。數據僅供參考、非投資建議，版權歸臺灣證券交易所。詳見 [../SKILL.md](../SKILL.md)。
