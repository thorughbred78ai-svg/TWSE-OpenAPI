# Telegram 查詢與推播範例 / Telegram query & push example

以 Python 標準函式庫（免安裝套件）直接查詢臺灣證券交易所公開 OpenAPI（與本儀表板相同上游、免 API Key），提供 Telegram 指令查詢與個股日成交更新訂閱推播。資料為每日批次快照、非即時行情；僅供參考，非投資建議，版權歸臺灣證券交易所。

A standard-library-only Python example that queries the public TWSE OpenAPI directly (the same upstream this dashboard consumes; no API key) for Telegram queries and per-stock daily-trading update pushes. Daily batch snapshot, not real-time quotes; not investment advice.

## 安全 / Security

- Bot token 只從環境變數 `TELEGRAM_BOT_TOKEN` 讀取，**不要寫入 repo、不要貼到公開聊天室**。
- 只有 `TELEGRAM_ALLOWED_CHAT_IDS` 白名單內的 chat 可查詢與訂閱；未授權者僅能用 `/id` 取得自己的 chat id。
- 訂閱狀態存於本機 `telegram_subscriptions.json`（已列入 `telegram/.gitignore`），不含 token。

The token is read only from `TELEGRAM_BOT_TOKEN`; never commit it. Only allow-listed chat IDs can query or subscribe; others can only use `/id`.

## 啟動 / Run

向 BotFather 建立自己的 bot，然後：

```bash
export TELEGRAM_BOT_TOKEN='（向 BotFather 取得，勿寫入 repo）'
export TELEGRAM_ALLOWED_CHAT_IDS='（你的 chat id，多個以逗號分隔）'
python3 telegram/bot.py
```

不知道 chat id 時，先只設 token 啟動，對 bot 傳 `/id`，再把回覆值加入白名單並重新啟動。

可選環境變數：`TWSE_API_BASE`（預設 `https://openapi.twse.com.tw/v1`）、`TELEGRAM_PUSH_INTERVAL_SECS`（推播檢查間隔，預設 3600 秒）、`TELEGRAM_STATE_PATH`。

## 指令 / Commands

| 指令 | 說明 |
|---|---|
| `/market` | 大盤統計 |
| `/stock <代號或名稱>` | 個股日成交 |
| `/value <代號或名稱>` | 本益比、殖利率、股價淨值比 |
| `/revenue <代號或名稱>` | 每月營業收入 |
| `/dividend <代號或名稱>` | 股利分派 |
| `/company <代號或名稱>` | 公司基本資料 |
| `/subscribe <代號>` | 訂閱該股日成交更新推播（資料變更才推，去重） |
| `/unsubscribe、/subscriptions` | 取消／查看訂閱 |
| `/id` | 顯示 chat id |

也可直接輸入「大盤」。

## 測試 / Test

```bash
python3 telegram/bot.py --self-test          # 離線邏輯測試
python3 -m unittest discover -s telegram -v  # 單元測試（含 mock 推播去重）
python3 telegram/bot.py --dry-run            # 執行查詢路徑並印出，不連 Telegram
```

## 限制 / Limitations

- 範例採 long polling、單機 JSON 狀態，適合個人／小規模使用；多人正式服務請改 webhook、資料庫與權限控管。
- 推播依個股資料列內容雜湊去重，同一份日成交資料只推一次。上游欄位與更新時點以 TWSE 公布為準；請勿高頻查詢上游。
- Pushes de-duplicate by the stock row's content hash, so one daily snapshot pushes once. Upstream fields and timing follow TWSE; do not poll the upstream aggressively.
