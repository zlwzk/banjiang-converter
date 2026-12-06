# -*- coding: utf-8 -*-
"""统一持久化：历史记录、收藏夹、设置、答题统计、错题本、背词卡片状态（JSON）"""
import json
import os
import time
from datetime import datetime, date

APP_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "BanJiangConverter")
STORE_PATH = os.path.join(APP_DIR, "store.json")

DEFAULTS = {
    "history": [],        # [{zh, en, kind, normal, ts}]
    "favorites": [],      # [{zh, en, note, normal, kind, ts}]
    "settings": {"theme": "light", "daily_goal": 10},
    # stats：猜词挑战与词汇学习两套数据分开记账，互不打通
    "stats": {
        # 散装猜词挑战
        "score": 0, "total": 0, "best_streak": 0, "convert_count": 0,
        # 四六级词汇学习（独立）
        "v_score": 0, "v_total": 0, "v_known": 0,
        # 打卡
        "study_dates": [], "streak": 0,
        "today": {"date": "", "new": 0, "review": 0},
    },
    "wrong": [],          # 猜词错题 [{zh, en}]
    "vocab_wrong": [],    # 词汇错题 [word]（独立于猜词错题本）
    "cards": {},          # SM-2 间隔重复状态 {word: {reps, interval, ef, due, status}}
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
        # 嵌套字段补齐（兼容旧版本数据）
        merged["settings"].setdefault("daily_goal", 10)
        for k, v in DEFAULTS["stats"].items():
            merged["stats"].setdefault(k, v if not isinstance(v, dict) else json.loads(json.dumps(v)))
        merged["stats"].setdefault("v_score", 0)
        merged["stats"].setdefault("v_total", 0)
        merged["stats"].setdefault("v_known", 0)
        merged["stats"].setdefault("study_dates", [])
        merged["stats"].setdefault("streak", 0)
        merged["stats"].setdefault("today", {"date": "", "new": 0, "review": 0})
        merged.setdefault("vocab_wrong", [])
        merged.setdefault("cards", {})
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
def add_history(zh: str, en: str, kind: str = "banjiang", normal: str = ""):
    if not zh or not en:
        return
    def m(d):
        d["history"] = [x for x in d["history"] if x["zh"] != zh]
        d["history"].insert(0, {"zh": zh, "en": en, "kind": kind,
                                "normal": normal or "", "ts": int(time.time())})
        d["history"] = d["history"][:MAX_HISTORY]
    _update(m)


def clear_history():
    _update(lambda d: d.update(history=[]))


# ---------- 收藏夹 ----------
def add_favorite(zh: str, en: str, note: str = "", normal: str = "", kind: str = "banjiang"):
    def m(d):
        d["favorites"] = [x for x in d["favorites"] if x["zh"] != zh]
        d["favorites"].insert(0, {"zh": zh, "en": en, "note": note.strip(),
                                  "normal": normal or "", "kind": kind, "ts": int(time.time())})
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


def get_daily_goal() -> int:
    return int(load()["settings"].get("daily_goal", 10))


def set_daily_goal(n: int):
    _update(lambda d: d["settings"].update(daily_goal=max(1, int(n))))


# ---------- 猜词挑战统计 / 错题（散装梗，保持原有口径） ----------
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


# ---------- 词汇学习统计 / 错题（独立，不与猜词打通） ----------
def record_vocab(ok: bool, word: str):
    def m(d):
        d["stats"]["v_total"] += 1
        if ok:
            d["stats"]["v_score"] += 1
            if word and word in d["vocab_wrong"]:
                d["vocab_wrong"].remove(word)
        else:
            if word and word not in d["vocab_wrong"]:
                d["vocab_wrong"].append(word)
    _update(m)


def add_vocab_wrong(word: str):
    if not word:
        return
    _update(lambda d: word not in d["vocab_wrong"] and d["vocab_wrong"].append(word))


def remove_vocab_wrong(word: str):
    _update(lambda d: d["vocab_wrong"].remove(word) if word in d["vocab_wrong"] else None)


def clear_vocab_wrong():
    _update(lambda d: d.update(vocab_wrong=[]))


def known_count() -> int:
    return sum(1 for c in load()["cards"].values() if c.get("status") == "known")


# ---------- 转换累计 ----------
def incr_convert():
    def m(d):
        d["stats"]["convert_count"] = d["stats"].get("convert_count", 0) + 1
    _update(m)


# ---------- 背词卡片（SM-2 状态） ----------
def get_card(word: str) -> dict:
    return load()["cards"].get(word, {})


def save_card(word: str, card: dict):
    def m(d):
        d["cards"][word] = card
    _update(m)


def all_cards() -> dict:
    return load()["cards"]


# ---------- 打卡与学习报告 ----------
def _today_str() -> str:
    return date.today().isoformat()


def mark_study(kind: str = "new"):
    """记录一次学习动作。kind: 'new' 新学 / 'review' 复习。"""
    today = _today_str()
    def m(d):
        dates = d["stats"].setdefault("study_dates", [])
        if today not in dates:
            dates.append(today)
        today_bucket = d["stats"].setdefault("today", {"date": "", "new": 0, "review": 0})
        if today_bucket["date"] != today:
            today_bucket.update(date=today, new=0, review=0)
        today_bucket[kind] = today_bucket.get(kind, 0) + 1
        d["stats"]["streak"] = _calc_streak(dates)
    _update(m)


def _calc_streak(dates: list) -> int:
    """从今天（或昨天）往前连续打卡天数。"""
    if not dates:
        return 0
    s = set(dates)
    cur = date.today()
    if cur.isoformat() not in s:
        cur = cur.fromordinal(cur.toordinal() - 1)  # 今天还没打卡，从昨天起算
    streak = 0
    while cur.isoformat() in s:
        streak += 1
        cur = cur.fromordinal(cur.toordinal() - 1)
    return streak


def study_report() -> dict:
    data = load()
    st = data["stats"]
    v_total = st.get("v_total", 0)
    accuracy = round(st["v_score"] / v_total * 100) if v_total else 0
    today = st.get("today", {"date": "", "new": 0, "review": 0})
    today_count = (today.get("new", 0) + today.get("review", 0)) if today.get("date") == _today_str() else 0
    return {
        "today": today_count,
        "today_new": today.get("new", 0) if today.get("date") == _today_str() else 0,
        "today_review": today.get("review", 0) if today.get("date") == _today_str() else 0,
        "v_total": v_total,
        "v_score": st.get("v_score", 0),
        "accuracy": accuracy,
        "streak": st.get("streak", 0),
        "known": known_count(),
        "goal": get_daily_goal(),
        "wrong": len(data.get("vocab_wrong", [])),
    }
