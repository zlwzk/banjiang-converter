# -*- coding: utf-8 -*-
"""用户自定义谐音词库：JSON 持久化到 %APPDATA%/BanJiangConverter/"""
import json
import os

APP_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "BanJiangConverter")
DB_PATH = os.path.join(APP_DIR, "custom_words.json")


def _ensure_dir():
    os.makedirs(APP_DIR, exist_ok=True)


def load():
    """读取自定义词库，返回 dict[中文词] = 英文词"""
    if not os.path.exists(DB_PATH):
        return {}
    try:
        with open(DB_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save(words: dict):
    _ensure_dir()
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False, indent=2)


def add(word: str, en: str):
    word = word.strip()
    en = en.strip()
    if not word or not en:
        return False
    words = load()
    words[word] = en
    save(words)
    return True


def remove(word: str):
    words = load()
    if word in words:
        del words[word]
        save(words)
        return True
    return False


def bulk_import(words: dict, merge: bool = True) -> int:
    """批量导入 {字词: 英文词}；merge=True 合并，False 覆盖。返回导入条数。"""
    cur = load() if merge else {}
    count = 0
    for w, en in words.items():
        w, en = str(w).strip(), str(en).strip()
        if w and en:
            cur[w] = en
            count += 1
    save(cur)
    return count


def clear_all():
    """还原默认：清空全部自定义谐音词。"""
    save({})
