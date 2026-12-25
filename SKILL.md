---
name: twse-openapi-dashboard
description: Use when the user asks to build, run, audit, or interpret this TWSE OpenAPI dashboard — e.g. fetching Taiwan Stock Exchange listed-stock / market statistics, regenerating the static site (public/index.html + data.json), running the data-audit report, or answering questions from the generated data.json (stock search, PE/dividend yield, monthly revenue, dividends, company/industry data). Not investment advice and not a real-time quote service.
---

# TWSE OpenAPI Dashboard（TWSE 上市個股及大盤統計資訊儀表板）

## 用途 / Purpose

Python 標準函式庫腳本（無第三方相依、無 API key）從臺灣證券交易所 OpenAPI 抓取 6 個資料集，另擷取近 12 個月產業趨勢，產生靜態儀表板網站（`public/index.html`＋`public/data.json`），由 GitHub Actions 每日建置並部署至 GitHub Pages。另附資料核對工具 `twse_data_audit.py` 產出 JSON／CSV 驗證報告。

A stdlib-only Python builder that fetches six TWSE OpenAPI datasets (plus 12-month industry trend history), generates a static dashboard (`public/index.html` + `public/data.json`), and is deployed daily via GitHub Actions to GitHub Pages. A companion audit script emits JSON/CSV validation reports. No API key required.

## 觸發情境 / When to use

- 「重新建置 TWSE 儀表板」「跑資料核對」「今天資料有沒有抓成功／日期對不對」
- 「用 data.json 查某股票代號／公司、產業別、本益比殖利率、月營收、股利」
- 修改 `build.py` 端點、頁籤或 `twse_data_audit.py` 檢查邏輯後需驗證。

不適用：即時／盤中報價、下單交易、投資建議。

## 安裝與啟動 / Install & run

需 Python 3（CI 使用 3.11）與可連線至 TWSE／MOPS 官方站台的網路；無需安裝套件、無需 API key、無環境變數。

```bash
python3 build.py            # 產生 public/index.html、public/data.json、public/favicon.svg
python3 twse_data_audit.py  # 產生 twse_validation_report.json、twse_industry_validation.csv
```

兩支腳本皆無命令列參數。`build.py` 結束時印出總記錄數、異常端點數與產物路徑；`twse_data_audit.py` 若任一端點抓取失敗，仍先寫出報告再以錯誤訊息結束（非零 exit）。預覽：以瀏覽器開啟 `public/index.html`，或部署至 GitHub Pages（workflow 每日 UTC 06:00、push `main`/`master`、手動觸發；部署至 `gh-pages` 分支）。

## 介面說明 / Interface

**本專案不提供自己的 HTTP API 或伺服器**；它是上游 TWSE OpenAPI 的消費者＋靜態網站產生器。完整盤點（上游端點、函式、產物格式）見 [docs/API.md](docs/API.md)。六個頁籤／資料集：大盤統計（`mi_index`）、個股日成交（`stock_day`）、本益比殖利率（`bwibbu`）、每月營業收入（`revenue`）、股利分派（`dividend`）、公司基本資料（`company`）。儀表板支援關鍵字搜尋（代號／名稱）、欄位排序、產業別篩選，皆為前端對已內嵌資料的操作。

### 輸入／輸出範例 / Input & output example

輸入：無參數；資料來自上游端點，例如 `GET https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL`（由程式發出，使用者不需自行呼叫）。

輸出 `public/data.json` 結構（以 tab_id 為鍵）：

```json
{
  "stock_day": {
    "id": "exchangeReport/STOCK_DAY_ALL",
    "tab_id": "stock_day",
    "title": "上市個股日成交資訊",
    "data": [ { "Code": "2330", "...": "上游原始欄位，未改名" } ],
    "count": 0,
    "has_error": false
  }
}
```

（`count` 為實際筆數；上游失敗時 `data` 為 `{"error": "...", "url": "..."}` 且 `has_error: true`，其餘頁籤照常產生。）

## Agent 操作守則 / Agent guidance

1. 回答數據問題前先確認 `data.json` 的建置時間與各頁籤 `has_error`／資料日期；舊產物不可當今日資料。需要最新資料時重跑 `build.py`（注意上游更新時點與假日無新資料）。
2. 引用數字時註明資料日期與來源端點，並聲明非投資建議。
3. 上游欄位名稱以實際回傳為準（中英文欄名並存，程式以多組候選欄名容錯）；不要憑記憶假設欄位存在，先檢查產物。
4. 修改端點或欄位邏輯後，跑 `build.py` 與 `twse_data_audit.py` 驗證，並檢查產物筆數與日期交集檢查結果。
5. MCP：本專案**未內建 MCP server**，見 [mcp/README.md](mcp/README.md) 的建議映射（未隨專案發布／測試）。

## 限制與安全 / Limits & safety

- 資料為每日批次快照，非即時行情；建置排程為 UTC 06:00（台灣時間 14:00），假日或上游延遲時資料日期可能落後。
- 上游端點失敗時該頁籤顯示異常（`has_error`）；近 12 個月趨勢擷取（MOPS 月營收頁、TWSE 月底成交快照）失敗月份直接略過、不造值，可能造成趨勢缺月。
- 無 API key、無帳號資訊；請勿把個人持股、證券帳號等資料寫入 repo 或產物。公開部署的 Pages 僅含公開市場資料。
- 資料版權歸臺灣證券交易所；本專案程式碼為 MIT。數據僅供資訊參考，不構成投資建議，重要決策請回官方來源核對。

## 雙語摘要 / Bilingual summary

- 中文：免 key 的 TWSE OpenAPI 靜態儀表板產生器＋資料核對工具；輸入為上游公開端點，輸出為靜態網站、data.json 與驗證報告。無自有 HTTP API、無 MCP server。
- English: A key-free TWSE OpenAPI static-dashboard builder plus data-audit tool; inputs are upstream public endpoints, outputs are a static site, `data.json`, and validation reports. No first-party HTTP API and no built-in MCP server.
