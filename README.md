# Taiwan TWSE OpenAPI Dashboard — Taiwan stocks without a data vendor

> **Maintenance status: frozen / 維護狀態：凍結。** No new features; security/dependency fixes only. For active development see [taiwan-gov-data-mcp](https://github.com/thorughbred78ai-svg/taiwan-gov-data-mcp) (Taiwan government open data MCP). 本專案已凍結新功能，僅修安全與依賴問題；現役開發請見 [taiwan-gov-data-mcp](https://github.com/thorughbred78ai-svg/taiwan-gov-data-mcp)。


<a id="english"></a>

> **Pain point:** Taiwan market data usually needs a paid terminal. This builds a stock and market-statistics dashboard from the free TWSE OpenAPI.

[English](#english) | [繁體中文](#zh-tw)

**One-line install:** `git clone https://github.com/thorughbred78ai-svg/TWSE-OpenAPI && cd TWSE-OpenAPI && python3 build.py`

![Screenshot](docs/screenshot.png)

**Ecosystem:** [Taiwan GIS AI](https://github.com/thorughbred78ai-svg/taiwan-gis-ai) · [Gov Data MCP](https://github.com/thorughbred78ai-svg/taiwan-gov-data-mcp) · [Showcase](https://thorughbred78ai-svg.github.io/)

---

<a id="zh-tw"></a>

# TWSE-OpenAPI

# TWSE 上市個股及大盤統計資訊儀表板

自動從臺灣證券交易所（TWSE）免費 OpenAPI 抓取上市股票核心資料，每日透過 GitHub Actions 建置並部署為靜態網站，發佈於 GitHub Pages。

---

## 功能特性

- **6 大核心資料頁籤**：大盤統計、個股日成交、本益比殖利率、每月營業收入、股利分派、公司基本資料
- **即時關鍵字搜尋**：每個頁籤獨立搜尋框，支援股票代號（如 `2330`）與公司名稱（如 `台積電`）搜尋
- **欄位排序**：點擊任意表格標題即可排序，自動解析數值（含逗號分隔與百分比格式）
- **產業別篩選**：在「上市公司基本資料」頁籤可選擇產業別進行篩選
- **每日自動更新**：透過 GitHub Actions 定時執行，無需手動維護
- **全免費**：使用 TWSE 公開 API，無需 API Key

---

## 資料來源

| 頁籤 | API 端點 | 說明 |
|---|---|---|
| 大盤統計資訊 | `exchangeReport/MI_INDEX` | 每日大盤成交統計、漲跌家數 |
| 上市個股日成交資訊 | `exchangeReport/STOCK_DAY_ALL` | 全部上市股票當日開高低收、成交量、成交金額 |
| 上市個股本益比殖利率 | `exchangeReport/BWIBBU_ALL` | 本益比、殖利率、股價淨值比 |
| 上市公司每月營業收入 | `opendata/t187ap05_L` | 當月營收、上月營收、去年同月、增減百分比 |
| 上市公司股利分派情形 | `opendata/t187ap45_L` | 現金股利、股票股利、除權息日期、股東會日期 |
| 上市公司基本資料 | `opendata/t187ap03_L` | 公司全名、產業別、統一編號、資本額、成立日期 |

所有資料來自 [臺灣證券交易所 OpenAPI](https://openapi.twse.com.tw/)。

---

## 線上預覽

部署網址：`https://<你的使用者名稱>.github.io/<儲存庫名稱>/`

---

## 專案結構

```
.
├── .github/
│   └── workflows/
│       └─ twse-api-dashboard.yml    # GitHub Actions 工作流程
├── build.py                           # 資料抓取與網站產生腳本
├── public/                            # 產物目錄（Actions 自動產生）
│   ├── index.html                     # 靜態儀表板網頁
│   └── data.json                      # 原始 JSON 資料
└── README.md                          # 本檔案
```

---

## 快速開始

### 1. 複製儲存庫

```bash
git clone https://github.com/<你的使用者名稱>/<儲存庫名稱>.git
cd <儲存庫名稱>
```

### 2. 本地執行建置

```bash
python build.py
```

執行後會在 `public/` 目錄產生 `index.html` 與 `data.json`。直接用瀏覽器開啟 `public/index.html` 即可預覽。

---

## GitHub Actions 自動部署

本專案已設定 GitHub Actions 工作流程，每日 UTC 06:00 自動抓取最新資料並部署至 GitHub Pages。

### 設定步驟

1. **上傳程式碼**
   ```bash
   git add build.py .github/workflows/twse-api-dashboard.yml README.md
   git commit -m "Initial commit"
   git push origin main
   ```

2. **設定 GitHub Pages**
   - 前往儲存庫 **Settings → Pages**
   - **Source** 選擇 **Deploy from a branch**
   - **Branch** 選擇 `gh-pages` / `root`
   - 點擊 **Save**

3. **手動觸發建置**
   - 前往 **Actions → Build and Deploy TWSE API Dashboard**
   - 點擊 **Run workflow → Run workflow**

4. **等待部署完成**
   - 工作流程約 1-2 分鐘完成
   - 完成後即可透過 GitHub Pages 網址瀏覽

---

## 使用說

### 搜尋資料

- 在每個頁籤頂部的搜尋框輸入關鍵字
- 支援股票代號（如 `2330`）或公司名稱（如 `台積電`）
- 搜尋結果即時篩選，符合的文字會以高亮標記

### 排序資料

- 點擊表格任意標題欄位即可排序
- 點擊順序：**升序 → 降序 → 恢復原始順序**
- 數值欄位（如成交金額、本益比、殖利率）會自動解析並按數值大小排序
- 文字欄位則按字母/筆畫排序

### 產業別篩選

- 在「上市公司基本資料」頁籤，頂部搜尋框右側會顯示「產業別」下拉選單
- 選擇特定產業別後，表格只顯示該產業的公司
- 可搭配搜尋框同時使用

---

## 工作流程設定檔

`.github/workflows/twse-api-dashboard.yml`：

```yaml
name: Build and Deploy TWSE API Dashboard

on:
  schedule:
    - cron: '0 6 * * *'    # 每日 UTC 06:00 執行
  workflow_dispatch:       # 支援手動觸發

permissions:
  contents: write
  pages: write
  id-token: write

concurrency:
  group: "pages"
  cancel-in-progress: false

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Setup Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Build site
        run: python build.py

      - name: Deploy to GitHub Pages
        uses: peaceiris/actions-gh-pages@v4
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          publish_dir: ./public
          publish_branch: gh-pages
```

---

## 注意事項

- TWSE OpenAPI 為免費公開資料，**無需申請 API Key**
- 資料更新頻率為每日，建置時間為 UTC 06:00（台灣時間 14:00）
- 若 API 端點暫時無法存取，頁面會顯示異常狀態並保留上次成功建置的資料
- 本專案僅供資訊參考，不構成任何投資建議

---

## 技術棧

- **資料抓取**：Python 3 + `urllib`
- **靜態網站**：純 HTML / CSS / JavaScript（無框架依賴）
- **部署**：GitHub Actions + GitHub Pages
- **字型**：Noto Sans TC、JetBrains Mono

---

## Telegram 查詢與推播範例

[`telegram/`](telegram/) 提供標準函式庫 Python Bot 範例：`/market`、`/stock`、`/value`、`/revenue`、`/dividend`、`/company` 指令查詢 TWSE 公開 OpenAPI 與個股日成交更新訂閱推播。token 只走環境變數、chat id 白名單，詳見 [telegram/README.md](telegram/README.md)。

### Telegram query & push example

[`telegram/`](telegram/) contains a standard-library Python bot example: `/market`, `/stock`, `/value`, `/revenue`, `/dividend`, `/company` queries against the public TWSE OpenAPI plus per-stock daily-trading update pushes. Token via environment only, chat-ID allow-list; see [telegram/README.md](telegram/README.md).
## 授權

本專案程式碼採用 MIT License。資料來源與版權歸臺灣證券交易所所有。

---

## 致謝

- [臺灣證券交易所 OpenAPI](https://openapi.twse.com.tw/)
- [peaceiris/actions-gh-pages](https://github.com/peaceiris/actions-gh-pages)

## AI Agent / Skill / MCP

- **Skill**：[SKILL.md](SKILL.md) 提供 AI agent 建置、核對與解讀本儀表板的觸發情境、啟動方式、輸入輸出與安全守則。
- **API**：本專案**不提供自有 HTTP API**，為 TWSE OpenAPI 消費端＋靜態網站產生器；上游端點、CLI、函式與產物格式盤點見 [docs/API.md](docs/API.md)。
- **MCP**：**未內建 MCP server**；建議 tool 映射與 wrapper 範例（未隨專案發布／測試）見 [mcp/README.md](mcp/README.md)。資料為每日批次快照、非即時行情、非投資建議。

- **Skill**: [SKILL.md](SKILL.md) describes when an AI agent should build, audit, or interpret this dashboard, how to run it, its inputs/outputs, and safety rules.
- **API**: This project provides **no first-party HTTP API**; it consumes the TWSE OpenAPI and generates a static site. See [docs/API.md](docs/API.md) for upstream endpoints, CLI, functions, and output formats.
- **MCP**: **No MCP server is built in**; see [mcp/README.md](mcp/README.md) for a suggested (not shipped/tested) tool mapping and wrapper example. Data is a daily snapshot — not real-time quotes and not investment advice.


## 授權 / License

本專案採用 MIT License，詳見 [LICENSE](LICENSE)。創作者：HHHuang。

This project is licensed under the MIT License. See [LICENSE](LICENSE). Creator: HHHuang.

---

## Offline behaviour / 離線行為

- 繁體中文：本機服務與本機資料可離線使用，但前端 CDN 資源（函式庫/字型）需連網，離線時版面或部分前端功能可能降級；需查詢上游資料的功能在斷網時無法更新，不得把舊資料視為即時狀態。本套未提供 service worker 離線快取。
- English: The local service and local data work offline, but front-end CDN assets (libraries/fonts) need connectivity, so layout or some front-end features may degrade offline; features that query upstream data cannot update while disconnected, and stale data must not be treated as live. No service-worker offline cache is provided.

## Batch C flagship parity / 旗艦比照改版 (2026-12-31, unreleased / 未發布)

- 日夜主題 Primer+Linear（build.py 模板附加 CSS/JS，不改儀表板邏輯），
  localStorage `hhhuang-theme`，預設跟隨系統。
- 六語 UI 部分翻譯（AI 卡/主要文案）；README ja/ko/fr/de 摘要存根。
- 本套為靜態 Pages 站，無本機 AI 端點：AI 卡明示 cannot_judge，
  啟停無服務可閘門，不假造。證據類別見 docs/FLAGSHIP-PARITY.md；
  PMTiles 非 GIS 圖磚服務，明示 cannot_judge。
- 離線：已建置靜態頁可離線開啟，但 TWSE 資料需連網更新，過期資料
  不得視為即時結論（cannot_judge ≠ 安全）。
- MIT · HHHuang。無密鑰、無個資。


Dual-licensed under MIT OR Apache-2.0; see `LICENSE` and `LICENSE-APACHE`. 本專案採 MIT OR Apache-2.0 雙授權。
