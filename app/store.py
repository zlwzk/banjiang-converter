# -*- coding: utf-8 -*-
"""统一持久化：历史记录、收藏夹、设置、答题统计、错题本（JSON）"""
import json
import os
import time

APP_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "BanJiangConverter")
STORE_PATH = os.path.join(APP_DIR, "store.json")

DEFAULTS = {
    "history": [],        # [{zh, en, ts}]
    "favorites": [],      # [{zh, en, note, ts}]
    "settings": {"theme": "light"},
    "stats": {"score": 0, "total": 0, "best_streak": 0, "convert_count": 0},
    "wrong": [],          # 错题 [{zh, en}]
}

MAX_HISTORY = 100


def _ensure_dir():
    os.makedirs(APP_DIR, exist_ok=True)


def load() -> dict:
    if not os.path.exists(STORE_PATH):
        return json.loads(json.dumps(DEFAULTS))
    try:
        with open(STORE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        merged = json.loads(json.dumps(DEFAULTS))
        merged.update(data)
        merged["stats"].setdefault("convert_count", 0)
        return merged
    except Exception:
        return json.loads(json.dumps(DEFAULTS))


def save(data: dict):
    _ensure_dir()
    with open(STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _update(mutator):
    data = load()
    mutator(data)
    save(data)
    return data


# ---------- 历史记录 ----------
def add_history(zh: str, en: str):
    if not zh or not en:
        return
    def m(d):
        d["history"] = [x for x in d["history"] if x["zh"] != zh]
        d["history"].insert(0, {"zh": zh, "en": en, "ts": int(time.time())})
        d["history"] = d["history"][:MAX_HISTORY]
    _update(m)


def clear_history():
    _update(lambda d: d.update(history=[]))


# ---------- 收藏夹 ----------
def add_favorite(zh: str, en: str, note: str = ""):
    def m(d):
        d["favorites"] = [x for x in d["favorites"] if x["zh"] != zh]
        d["favorites"].insert(0, {"zh": zh, "en": en, "note": note.strip(), "ts": int(time.time())})
    _update(m)


def remove_favorite(zh: str):
    def m(d):
        d["favorites"] = [x for x in d["favorites"] if x["zh"] != zh]
    _update(m)


# ---------- 设置 ----------
def get_theme() -> str:
    return load()["settings"].get("theme", "light")


def set_theme(theme: str):
    _update(lambda d: d["settings"].update(theme=theme))


# ---------- 答题统计 / 错题 ----------
def record_quiz(ok: bool, zh: str, en: str, streak: int):
    def m(d):
        d["stats"]["total"] += 1
        if ok:
            d["stats"]["score"] += 1
            d["stats"]["best_streak"] = max(d["stats"]["best_streak"], streak)
        else:
            if {"zh": zh, "en": en} not in d["wrong"]:
                d["wrong"].append({"zh": zh, "en": en})
    _update(m)


def clear_wrong():
    _update(lambda d: d.update(wrong=[]))


# ---------- 转换累计 ----------
def incr_convert():
    def m(d):
        d["stats"]["convert_count"] = d["stats"].get("convert_count", 0) + 1
    _update(m)
