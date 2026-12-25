#!/usr/bin/env python3
"""Telegram query/push example for TWSE-OpenAPI.

Standard library only. Queries the public TWSE OpenAPI directly (the
same upstream this dashboard consumes; no API key). The bot token is
read from the environment and never stored in this repository. Only
chat IDs in TELEGRAM_ALLOWED_CHAT_IDS may query or subscribe. Daily
batch snapshot, not real-time quotes; not investment advice.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

API_BASE = os.environ.get("TWSE_API_BASE", "https://openapi.twse.com.tw/v1").rstrip("/")
STATE_PATH = Path(os.environ.get("TELEGRAM_STATE_PATH", "telegram_subscriptions.json"))
PUSH_INTERVAL_SECS = int(os.environ.get("TELEGRAM_PUSH_INTERVAL_SECS", "3600"))
MAX_MESSAGE = 3900
ERROR_HINT = f"請確認 TWSE OpenAPI 可連線（{API_BASE}）；資料為每日批次快照。"
PUSH_TITLE = "🔔 TWSE 個股資料更新"
ENDPOINTS = {
    "market": "exchangeReport/MI_INDEX",
    "stock": "exchangeReport/STOCK_DAY_ALL",
    "value": "exchangeReport/BWIBBU_ALL",
    "revenue": "opendata/t187ap05_L",
    "dividend": "opendata/t187ap45_L",
    "company": "opendata/t187ap03_L",
}

HELP = """TWSE 上市個股查詢 / TWSE OpenAPI
/market - 大盤統計
/stock <代號或名稱> - 個股日成交（例：/stock 2330）
/value <代號或名稱> - 本益比、殖利率、股價淨值比
/revenue <代號或名稱> - 每月營業收入
/dividend <代號或名稱> - 股利分派
/company <代號或名稱> - 公司基本資料
/subscribe <代號> - 訂閱該股日成交更新推播（資料變更才推，去重）
/unsubscribe、/subscriptions - 取消／查看訂閱
/id - 顯示 chat id（設定白名單用）
也可直接輸入：大盤
每日批次快照、非即時行情；僅供參考，非投資建議。"""


def allowed_chat_ids() -> set[str]:
    raw = os.environ.get("TELEGRAM_ALLOWED_CHAT_IDS", "")
    return {part.strip() for part in raw.split(",") if part.strip()}


def is_authorized(chat_id: Any) -> bool:
    return str(chat_id) in allowed_chat_ids()


def clip(text: str) -> str:
    return text if len(text) <= MAX_MESSAGE else text[: MAX_MESSAGE - 20] + "\n…（已截斷）"



def fetch_rows(kind: str) -> list[dict[str, Any]]:
    url = f"{API_BASE}/{ENDPOINTS[kind]}"
    req = urllib.request.Request(
        url, headers={"Accept": "application/json", "User-Agent": "TWSE-Dashboard/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data if isinstance(data, list) else []


def matching_rows(rows: list[dict[str, Any]], query: str) -> list[dict[str, Any]]:
    """Exact code match first, otherwise substring match on any field."""
    query = query.strip()
    if not query:
        return []
    exact = [r for r in rows
             if query in {str(r.get(k) or "") for k in
                          ("Code", "公司代號", "證券代號", "股票代號")}]
    if exact:
        return exact
    return [r for r in rows if any(query in str(v) for v in r.values())]


def format_row(row: dict[str, Any]) -> str:
    return "\n".join(f"{k}：{v}" for k, v in row.items() if str(v).strip())


def format_rows(rows: list[dict[str, Any]], heading: str, limit: int = 3) -> str:
    if not rows:
        return f"{heading}\n查無符合資料（請確認代號／名稱；資料為每日批次快照）。"
    body = "\n\n".join(format_row(r) for r in rows[:limit])
    return clip(f"{heading}（共 {len(rows)} 筆，顯示 {min(limit, len(rows))}）\n\n{body}"
                "\n\n非即時行情；僅供參考，非投資建議。")


def row_item(row: dict[str, Any]) -> dict[str, Any]:
    digest = hashlib.sha256(
        json.dumps(row, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]
    code = str(row.get("Code") or row.get("公司代號") or row.get("證券代號") or "")
    return {"id": f"{code}:{digest}", "title": code, "body": format_row(row)}


def fetch_items(keyword: str = "") -> list[dict[str, Any]]:
    if not keyword:
        raise ValueError("subscribe requires a stock code")
    return [row_item(r) for r in matching_rows(fetch_rows("stock"), keyword)]


def format_items(items: list[dict[str, Any]], heading: str, limit: int = 3) -> str:
    body = "\n\n".join(i["body"] for i in items[:limit])
    return clip(f"{heading}（{len(items)} 筆）\n\n{body}\n\n非即時行情；非投資建議。")


def load_state() -> dict[str, Any]:
    if not STATE_PATH.exists():
        return {"subscriptions": {}}
    try:
        data = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"subscriptions": {}}
    if not isinstance(data.get("subscriptions"), dict):
        data["subscriptions"] = {}
    return data


def save_state(state: dict[str, Any]) -> None:
    tmp = STATE_PATH.with_suffix(STATE_PATH.suffix + ".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(STATE_PATH)


def subscribe(chat_id: Any, keyword: str, state: dict[str, Any]) -> str:
    items = fetch_items(keyword)
    state["subscriptions"][str(chat_id)] = {
        "keyword": keyword,
        "seen_ids": [str(i["id"]) for i in items],
    }
    save_state(state)
    return (f"已訂閱「{keyword or '全部'}」警戒推播"
            f"（目前 {len(items)} 項警戒作為基準，不補推；新出現警戒才推）。")


def new_push_messages(state: dict[str, Any]) -> list[tuple[str, str]]:
    """Return (chat_id, text) for newly appearing items; updates state."""
    messages: list[tuple[str, str]] = []
    changed = False
    for chat_id, sub in list(state.get("subscriptions", {}).items()):
        keyword = str(sub.get("keyword") or "")
        items = fetch_items(keyword)
        seen = set(sub.get("seen_ids") or [])
        fresh = [i for i in items if str(i["id"]) not in seen]
        if fresh:
            messages.append((chat_id, format_items(
                fresh, f"{PUSH_TITLE}（{keyword or '全部'}）")))
        sub["seen_ids"] = [str(i["id"]) for i in items]
        changed = True
    if changed:
        save_state(state)
    return messages


def handle_command(command: str, arg: str) -> str | None:
    labels = {"/stock": ("stock", "📈 個股日成交"),
              "/value": ("value", "💹 本益比／殖利率"),
              "/revenue": ("revenue", "🧾 每月營業收入"),
              "/dividend": ("dividend", "🎁 股利分派"),
              "/company": ("company", "🏢 公司基本資料")}
    if command == "/market":
        return format_rows(fetch_rows("market"), "📊 大盤統計", limit=5)
    if command in labels:
        kind, label = labels[command]
        if not arg:
            return f"用法：{command} <代號或名稱>，例：{command} 2330"
        return format_rows(matching_rows(fetch_rows(kind), arg), f"{label}：{arg}")
    return None


ALIASES = {"大盤": "/market"}

_base_subscribe = subscribe


def subscribe(chat_id: Any, keyword: str, state: dict[str, Any]) -> str:
    if not keyword:
        return "用法：/subscribe <代號>，例：/subscribe 2330（資料變更才推播）。"
    return _base_subscribe(chat_id, keyword, state)


def handle_text(chat_id: Any, text: str, state: dict[str, Any]) -> str:
    text = (text or "").strip()
    if text in {"/id", "id"}:
        return f"chat id: {chat_id}\n請將此值加入 TELEGRAM_ALLOWED_CHAT_IDS 後重新啟動。"
    if not is_authorized(chat_id):
        return "未授權的 chat。請先傳 /id，並由管理者加入白名單。"
    if text in ALIASES:
        text = ALIASES[text]
    parts = text.split(maxsplit=1)
    command = parts[0].split("@", 1)[0].lower() if parts else ""
    arg = parts[1].strip() if len(parts) > 1 else ""
    try:
        if command in {"/start", "/help"}:
            return HELP
        if command == "/subscribe":
            return subscribe(chat_id, arg, state)
        if command == "/unsubscribe":
            existed = state["subscriptions"].pop(str(chat_id), None) is not None
            save_state(state)
            return "已取消訂閱。" if existed else "目前沒有訂閱。"
        if command == "/subscriptions":
            sub = state["subscriptions"].get(str(chat_id))
            return f"目前訂閱：{sub.get('keyword') or '全部'}" if sub else "目前沒有訂閱。"
        result = handle_command(command, arg)
        if result is not None:
            return result
    except Exception as exc:  # keep bot alive; never echo token-bearing URLs
        return f"查詢失敗：{type(exc).__name__}。{ERROR_HINT}"
    return HELP


class Telegram:
    def __init__(self, token: str):
        self.base = f"https://api.telegram.org/bot{token}"

    def call(self, method: str, payload: dict[str, Any]) -> dict[str, Any]:
        req = urllib.request.Request(
            f"{self.base}/{method}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=40) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def send(self, chat_id: Any, text: str) -> None:
        self.call("sendMessage", {"chat_id": chat_id, "text": clip(text),
                                  "disable_web_page_preview": True})


def run_bot() -> int:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    if not token:
        print("TELEGRAM_BOT_TOKEN is required", file=sys.stderr)
        return 2
    if not allowed_chat_ids():
        print("TELEGRAM_ALLOWED_CHAT_IDS is empty; only /id will answer", file=sys.stderr)
    tg = Telegram(token)
    state = load_state()
    offset = 0
    next_push = time.monotonic() + PUSH_INTERVAL_SECS
    while True:
        try:
            data = tg.call("getUpdates", {"offset": offset, "timeout": 5})
            for update in data.get("result", []):
                offset = max(offset, int(update.get("update_id", 0)) + 1)
                message = update.get("message") or {}
                chat_id = (message.get("chat") or {}).get("id")
                if chat_id is not None and message.get("text"):
                    tg.send(chat_id, handle_text(chat_id, message["text"], state))
            if time.monotonic() >= next_push:
                for chat_id, text in new_push_messages(state):
                    if is_authorized(chat_id):
                        tg.send(chat_id, text)
                next_push = time.monotonic() + PUSH_INTERVAL_SECS
        except KeyboardInterrupt:
            return 0
        except Exception as exc:
            print(f"polling error: {type(exc).__name__}", file=sys.stderr)
            time.sleep(5)


def dry_run() -> int:
    print(format_rows(fetch_rows("market"), "大盤統計", limit=3))
    return 0


def self_test() -> int:
    os.environ["TELEGRAM_ALLOWED_CHAT_IDS"] = "123"
    state: dict[str, Any] = {"subscriptions": {}}
    assert "未授權" in handle_text(999, "/market", state)
    assert "123" in handle_text(123, "/id", state)
    rows = [{"Code": "2330", "Name": "台積電", "ClosingPrice": "1000"},
            {"Code": "2317", "Name": "鴻海", "ClosingPrice": "200"}]
    assert matching_rows(rows, "2330") == [rows[0]]
    assert matching_rows(rows, "鴻海") == [rows[1]]
    assert "台積電" in format_rows([rows[0]], "測試")
    assert row_item(rows[0])["id"].startswith("2330:")
    print("self-test ok")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="offline logic test")
    parser.add_argument("--dry-run", action="store_true",
                        help="run the query path and print, no Telegram")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.dry_run:
        try:
            return dry_run()
        except Exception as exc:
            print(f"dry-run 失敗：{type(exc).__name__}。{ERROR_HINT}", file=sys.stderr)
            return 1
    return run_bot()


if __name__ == "__main__":
    raise SystemExit(main())
