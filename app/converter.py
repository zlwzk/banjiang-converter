# -*- coding: utf-8 -*-
"""核心转换引擎：中文 -> 散装英文（谐音拼装 + 词级连读合并 + 弱匹配标注）"""
import re
from pypinyin import pinyin, Style

import lexicon
import phrase_db

# 常见轻声 / 句尾多音字强制读音
LIGHT = {
    "了": "le", "的": "de", "地": "de", "得": "de", "吗": "ma", "呢": "ne",
    "吧": "ba", "呀": "ya", "啊": "a", "嘛": "ma", "呗": "bei", "哪": "na",
    "哇": "wa", "噢": "o",
}

# 外部手动指定的读音覆盖（字 -> 拼音）
OVERRIDE_PY = {}

PHRASE_KEYS = sorted(lexicon.PHRASE.keys(), key=lambda x: -len(x))
FINALS = sorted(lexicon.FINAL.keys(), key=lambda x: -len(x))


def set_override(ch: str, py: str):
    OVERRIDE_PY[ch] = py


def clear_overrides():
    OVERRIDE_PY.clear()


def _py_options(ch: str):
    """取一个字的全部候选读音（无声调），首选在第一位。"""
    if ch in LIGHT:
        return [LIGHT[ch]]
    if ch in OVERRIDE_PY:
        return [OVERRIDE_PY[ch]]
    opts = pinyin(ch, style=Style.NORMAL, heteronym=True)
    res = []
    for row in opts:
        for p in row:
            p = (p or "").lower()
            if p and p not in res:
                res.append(p)
    return res or [""]


def _py(ch: str) -> str:
    return _py_options(ch)[0]


def _final(py: str) -> str:
    for f in FINALS:
        if py.endswith(f):
            return lexicon.FINAL[f]
    return "uh"


def _cands(py: str):
    if py in lexicon.SYL:
        return lexicon.SYL[py], False
    return [_final(py)], True


def split_blocks(text: str):
    """最大正向匹配：自定义词库 > 内置连读词 > 单字。"""
    custom = phrase_db.load()
    blocks = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if not ("\u4e00" <= ch <= "\u9fff"):
            blocks.append({"kind": "raw", "text": ch, "pys": [], "options": [],
                            "cands": [ch], "idx": 0, "weak": False})
            i += 1
            continue

        hit = None
        for w in custom:
            if text.startswith(w, i):
                hit = w
                break
        if hit is None:
            for w in PHRASE_KEYS:
                if text.startswith(w, i):
                    hit = w
                    break

        if hit is not None:
            pys = [_py(c) for c in hit]
            if hit in custom:
                cands = [custom[hit]]
            else:
                cands = lexicon.PHRASE[hit]
            blocks.append({"kind": "phrase", "text": hit, "pys": pys, "options": [],
                           "cands": cands, "idx": 0, "weak": False})
            i += len(hit)
        else:
            opts = _py_options(ch)
            py = opts[0]
            cands, weak = _cands(py)
            blocks.append({"kind": "char", "text": ch, "pys": [py], "options": opts,
                           "cands": cands, "idx": 0, "weak": weak})
            i += 1
    return blocks


def _assemble(blocks):
    en_words, rows = [], []
    weak_count = 0
    for b in blocks:
        if b["kind"] == "raw":
            en_words.append(b["text"])
            continue
        word = b["cands"][b["idx"]] if b["cands"] else "uh"
        en_words.append(word)
        if b.get("weak"):
            weak_count += 1
        rows.append({
            "zh": b["text"],
            "py": " ".join(b["pys"]) if b["pys"] else "—",
            "en": word,
            "weak": bool(b.get("weak")),
            "options": b.get("options", []),
        })
    sentence = re.sub(r"\s+([，。！？、,.!?;:])", r"\1", " ".join(en_words)).strip()
    if sentence:
        sentence = sentence[0].upper() + sentence[1:]
    return {"en": sentence, "rows": rows, "blocks": blocks, "weak_count": weak_count}


def convert(text: str):
    """单句/整段转换。"""
    return _assemble(split_blocks(text))


def convert_lines(text: str):
    """批量：按行拆分，逐行转换。返回 [{line, en, rows, weak_count}]。"""
    out = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        res = convert(line)
        res["line"] = line
        out.append(res)
    return out


def reshuffle(blocks: list):
    """随机换一批候选词。"""
    import random
    for b in blocks:
        if b["kind"] == "raw" or len(b["cands"]) <= 1:
            continue
        n = random.randrange(len(b["cands"]))
        if n == b["idx"]:
            n = (n + 1) % len(b["cands"])
        b["idx"] = n
