# -*- coding: utf-8 -*-
"""正常翻译：中文 → 完整英文句子（在线免费接口，失败回退离线常用词典）"""
import urllib.parse
import urllib.request

# 离线兜底：常用词 / 短句对照（在线不可用时使用）
OFFLINE = {
    # 问候与礼貌
    "你好": "Hello", "您好": "Hello", "谢谢": "Thank you", "多谢": "Thanks",
    "再见": "Goodbye", "拜拜": "Bye bye", "对不起": "Sorry", "抱歉": "Sorry",
    "没关系": "It doesn't matter", "不客气": "You're welcome", "请": "Please",
    "早上好": "Good morning", "中午好": "Good afternoon", "晚上好": "Good evening",
    "晚安": "Good night", "你好吗": "How are you", "很高兴认识你": "Nice to meet you",
    # 情感与态度
    "我爱你": "I love you", "开心": "Happy", "快乐": "Happy", "幸福": "Happiness",
    "难过": "Sad", "生气": "Angry", "喜欢": "Like", "讨厌": "Hate", "希望": "Hope",
    "梦想": "Dream", "勇气": "Courage", "加油": "Come on",
    # 日常与学习
    "时间": "Time", "今天": "Today", "明天": "Tomorrow", "昨天": "Yesterday",
    "学校": "School", "老师": "Teacher", "同学": "Classmate", "学生": "Student",
    "朋友": "Friend", "工作": "Work", "生活": "Life", "世界": "World",
    "音乐": "Music", "电影": "Movie", "咖啡": "Coffee", "吃饭": "Have a meal",
    "出发": "Set off", "旅行": "Travel", "学习": "Study", "英语": "English",
    "书": "Book", "电脑": "Computer", "手机": "Mobile phone", "家": "Home",
    "水": "Water", "面包": "Bread", "苹果": "Apple", "太阳": "Sun", "月亮": "Moon",
    "天空": "Sky", "路": "Road", "梦想出发": "Chase your dream",
}

# 接口返回的告警 / 限流文本前缀，命中视为无效译文
_BAD_PREFIX = ("error", "my memory warning", "mymemory warning",
               "query length", "invalid", "the query")

_API = "https://api.mymemory.translated.net/get"


def _clean(text: str) -> str:
    text = (text or "").strip()
    if not text:
        return ""
    low = text.lower()
    if any(low.startswith(p) for p in _BAD_PREFIX):
        return ""
    return text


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
        text = _clean((data.get("responseData", {}) or {}).get("translatedText", ""))
        if text:
            return {"en": text, "source": "online"}
    except Exception:
        pass

    return {"en": "", "source": "fail"}
