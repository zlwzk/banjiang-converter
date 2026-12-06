# -*- coding: utf-8 -*-
"""简化版间隔重复（SM-2 思路）：按掌握度调度复习，弱词优先回炉。"""
import time

import store

DAY = 86400
EF_START = 2.5
EF_MIN = 1.3
KNOWN_INTERVAL = 21  # 间隔达到 21 天视为「已掌握」


def _fresh() -> dict:
    return {"reps": 0, "interval": 0, "ef": EF_START, "due": 0, "status": "new"}


def review(word: str, known: bool):
    """对一个词做一次复习评价。known=True 认识，False 再背（弱词）。"""
    now = time.time()
    card = store.get_card(word) or _fresh()
    reps = card.get("reps", 0)
    interval = card.get("interval", 0)
    ef = card.get("ef", EF_START)

    if known:
        reps += 1
        if reps == 1:
            interval = 1
        elif reps == 2:
            interval = 6
        else:
            interval = round(interval * ef)
        ef = min(2.8, ef + 0.05)
        status = "known" if interval >= KNOWN_INTERVAL else "learning"
        store.remove_vocab_wrong(word)
    else:
        # 再背：重置回短期，易度因子下调，进生词本
        interval = 1
        ef = max(EF_MIN, ef - 0.15)
        status = "learning"
        store.add_vocab_wrong(word)

    card.update(reps=reps, interval=interval, ef=round(ef, 2),
                due=now + interval * DAY, status=status)
    store.save_card(word, card)
    return card


def is_due(card: dict, now: float = None) -> bool:
    if not card:
        return True  # 新词视为待学
    if card.get("status") == "new":
        return True
    return (card.get("due", 0) or 0) <= (now or time.time())


def due_words(words: list) -> list:
    """从词表中筛出今天到期 / 新词 / 弱词，优先复习弱词与到期词。"""
    now = time.time()
    due, fresh = [], []
    for w in words:
        card = store.get_card(w)
        if store.get_card(w):
            if is_due(card, now):
                due.append(w)
        else:
            fresh.append(w)
    return due + fresh


def status_text(card: dict) -> str:
    if not card:
        return "未学"
    return {"new": "新词", "learning": "学习中", "known": "已掌握"}.get(card.get("status"), "学习中")
