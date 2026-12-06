# -*- coding: utf-8 -*-
"""英文回译：把散装英文反推为最可能的中文词 / 拼音音节（娱乐向推测）"""
import re

import lexicon

# 英文词 -> 中文词（内置连读词反向）
_PHRASE_REV = {}
for zh, ens in lexicon.PHRASE.items():
    for en in ens:
        _PHRASE_REV[en.lower()] = zh

# 英文词 -> 拼音音节候选列表（单字音反向；同一英文词可能对应多个拼音）
_SYL_REV = {}
for py, ens in lexicon.SYL.items():
    for en in ens:
        _SYL_REV.setdefault(en.lower(), [])
        if py not in _SYL_REV[en.lower()]:
            _SYL_REV[en.lower()].append(py)


def translate_back(en_text: str):
    """返回 {guess: 推测串, detail: [{en, guess}]}"""
    tokens = re.findall(r"[A-Za-z']+", en_text.lower())
    detail, guess_parts = [], []
    for tok in tokens:
        if tok in _PHRASE_REV:
            guess = _PHRASE_REV[tok]
            guess_parts.append(guess)
            detail.append({"en": tok, "guess": guess})
        elif tok in _SYL_REV:
            cands = _SYL_REV[tok]
            guess_parts.append(cands[0])  # 汇总只取首选，减少杂乱
            detail.append({"en": tok, "guess": "/".join(cands)})
        else:
            guess_parts.append("?")
            detail.append({"en": tok, "guess": "?"})
    return {"guess": " ".join(guess_parts), "detail": detail}
