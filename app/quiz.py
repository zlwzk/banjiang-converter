# -*- coding: utf-8 -*-
"""猜词挑战：题库 + 出题 + 判定 + 错题本 + 持久化统计"""
import random
import re

import store

# (中文, 散装英文)
BANK = [
    ("好了伤疤忘了疼", "Hold the son but wanna the ten"),
    ("玩得好开心呀", "One day hold kind yeah"),
    ("我", "Wall"),
    ("体面", "Body face"),
    ("什么", "Some"),
    ("朋友", "Friend"),
    ("我们", "Woman"),
    ("咖啡", "Coffee"),
    ("时间", "Time"),
    ("世界", "World"),
    ("音乐", "Music"),
    ("工作", "Work"),
    ("生活", "Life"),
    ("谢谢", "Share"),
    ("再见", "Bye"),
    ("电脑", "Deny"),
    ("手机", "Show"),
    ("睡觉", "Sleep"),
    ("漂亮", "Pretty"),
    ("快乐", "Color"),
    ("幸福", "Shore"),
    ("电影", "Cinema"),
    ("妈妈", "Mom"),
    ("爸爸", "Bar"),
    ("老师", "Nurse"),
    ("学校", "School"),
    ("早上", "Morning"),
    ("晚上", "Sunset"),
    ("出发", "Chief"),
    ("开心", "Kind"),
    ("吃饭", "Chef"),
]


def _norm(s: str) -> str:
    return re.sub(r"[\s,.!?;:，。！？、'’]", "", s.lower())


class Quiz:
    def __init__(self, mode: str = "zh2en", wrong_only: bool = False):
        self.mode = mode
        if wrong_only:
            wrong = store.load().get("wrong", [])
            self.bank = [(w["zh"], w["en"]) for w in wrong]
        else:
            self.bank = BANK
        self.order = list(range(len(self.bank)))
        random.shuffle(self.order)
        self.pos = 0
        self.score = 0
        self.streak = 0
        self.total = 0
        self.current = None

    def next_question(self):
        if self.pos >= len(self.order):
            self.current = None
            return None
        self.current = self.bank[self.order[self.pos]]
        self.pos += 1
        return self.prompt()

    def prompt(self):
        zh, en = self.current
        if self.mode == "zh2en":
            return f"「{zh}」的散装英文是？"
        return f"「{en}」对应的中文是？"

    def judge(self, answer: str):
        zh, en = self.current
        correct = en if self.mode == "zh2en" else zh
        ok = _norm(answer) == _norm(correct)
        self.total += 1
        if ok:
            self.score += 1
            self.streak += 1
        else:
            self.streak = 0
        # 持久化统计与错题
        store.record_quiz(ok, zh, en, self.streak)
        return ok, correct

    def summary(self):
        stats = store.load()["stats"]
        return f"本轮 {self.score}/{self.total} · 当前连胜 {self.streak} · 历史最佳 {stats['best_streak']}"
