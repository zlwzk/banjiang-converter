# -*- coding: utf-8 -*-
"""正常翻译：中文 → 完整英文句子（在线免费接口，失败回退离线常用词典）"""
import urllib.parse
import urllib.request

# 离线兜底：常用词 / 短句对照（在线不可用时使用）
OFFLINE = {
    "你好": "Hello",
    "谢谢": "Thank you",
    "再见": "Goodbye",
    "对不起": "Sorry",
    "没关系": "It doesn't matter",
    "早上好": "Good morning",
    "晚上好": "Good evening",
    "晚安": "Good night",
    "我爱你": "I love you",
    "时间": "Time",
    "学校": "School",
    "老师": "Teacher",
    "同学": "Classmate",
    "朋友": "Friend",
    "工作": "Work",
    "生活": "Life",
    "世界": "World",
    "音乐": "Music",
    "电影": "Movie",
    "咖啡": "Coffee",
    "快乐": "Happiness",
    "幸福": "Happiness",
    "出发": "Set off",
    "开心": "Happy",
}

_API = "https://api.mymemory.translated.net/get"


def translate_normal(zh: str) -> dict:
    """返回 {en: 英文译文, source: online/offline/fail}"""
    zh = (zh or "").strip()
    if not zh:
        return {"en": "", "source": "fail"}

    # 先查离线兜底
    if zh in OFFLINE:
        return {"en": OFFLINE[zh], "source": "offline"}

    try:
        params = urllib.parse.urlencode({"q": zh, "langpair": "zh-CN|en"})
        url = f"{_API}?{params}"
        req = urllib.request.Request(url, headers={"User-Agent": "BanJiangConverter/1.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            import json
            data = json.loads(resp.read().decode("utf-8"))
        text = (data.get("responseData", {}) or {}).get("translatedText", "")
        if text and not text.lower().startswith("error"):
            return {"en": text.strip(), "source": "online"}
    except Exception:
        pass

    return {"en": "", "source": "fail"}
