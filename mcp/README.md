# MCP 說明 / MCP notes

## 現況（誠實標示）/ Current status

**本專案未內建 MCP server**，repo 內沒有 MCP 相關程式碼、設定或相依套件，也沒有自有 HTTP API。本專案是上游 TWSE OpenAPI 的消費端＋靜態網站產生器；agent 目前可直接執行 `build.py`／`twse_data_audit.py`，或讀取產物 `public/data.json` 與核對報告，介面見 [../docs/API.md](../docs/API.md)。

This project ships **no MCP server** and no first-party HTTP API. Agents can run the two Python scripts directly or read the generated `public/data.json` / audit reports.

## 建議 tool 映射（未隨專案發布／未測試）/ Suggested tool mapping (not shipped, not tested)

| 建議 tool | 輸入 | 輸出 | 對應現有介面 |
|---|---|---|---|
| `twse_build_dashboard` | 無（或 `timeout`） | 總記錄數、異常端點數、產物路徑 | 執行 `python3 build.py` |
| `twse_audit_data` | 無 | 日期交集檢查狀態、勾稽結果、市場摘要 | 執行 `python3 twse_data_audit.py` 後讀 `twse_validation_report.json` |
| `twse_list_datasets` | 無 | 6 個 tab_id、端點、筆數、`has_error` | 讀 `public/data.json`（不連網） |
| `twse_search_stock` | `query`（代號或名稱關鍵字）、可選 `tab_id` | 符合列（原樣欄位）與資料日期 | 對 `public/data.json` 各頁籤 data 做唯讀搜尋 |
| `twse_get_dataset` | `tab_id`、可選 `limit` | 該頁籤資料列 | 讀 `public/data.json` 對應鍵 |

所有 tool 皆唯讀；不建議提供下單、持股或任何寫入型 tool。查詢型 tool 應回報產物建置時間／資料日期，避免把舊快照當即時資料；需要最新資料時先呼叫 `twse_build_dashboard`（注意上游更新時點與呼叫頻率，勿高頻重抓）。

## Wrapper 範例（示意，未隨專案發布／未測試）/ Illustrative wrapper (not shipped, not tested)

以下僅示範以標準函式庫讀取產物的 handler 形狀，正式 MCP 封裝需另以官方 MCP SDK 實作並測試：

```python
# 示意：唯讀查詢 public/data.json，不連網
import json
from pathlib import Path

def search_stock(query: str, tab_id: str = "stock_day", limit: int = 20) -> dict:
    data = json.loads(Path("public/data.json").read_text(encoding="utf-8"))
    tab = data.get(tab_id, {})
    rows = tab.get("data") if isinstance(tab.get("data"), list) else []
    hits = [r for r in rows if query in json.dumps(r, ensure_ascii=False)][:limit]
    return {
        "tab_id": tab_id,
        "has_error": tab.get("has_error", True),
        "count": tab.get("count", 0),
        "hits": hits,
        "note": "每日批次快照，非即時行情、非投資建議；請確認資料日期。",
    }
```

若要正式支援 MCP，建議步驟：(1) 以官方 MCP SDK 包裝上述唯讀 tools；(2) 建置／核對 tool 設 timeout 並限制併發，避免對上游高頻請求；(3) 回傳一律附資料日期與 `has_error` 狀態。

## 安全提醒 / Safety

- 無 API key 可外洩，但也不要把個人持股、證券帳號寫入 wrapper 設定或 repo。
- 數據版權歸臺灣證券交易所；引用時註明來源與日期，並聲明非投資建議。
