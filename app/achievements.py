# -*- coding: utf-8 -*-
"""成就墙：按连胜、收藏、转换、背词、打卡解锁徽章。"""
import store


def evaluate():
    data = store.load()
    stats = data["stats"]
    fav = len(data["favorites"])
    bs = stats.get("best_streak", 0)
    cc = stats.get("convert_count", 0)
    v_total = stats.get("v_total", 0)
    streak = stats.get("streak", 0)
    known = store.known_count()

    badges = [
        # 连胜（散装猜词）
        ("连胜新手", "猜词最佳连胜 ≥ 3", bs >= 3),
        ("连胜达人", "猜词最佳连胜 ≥ 5", bs >= 5),
        ("连胜王者", "猜词最佳连胜 ≥ 10", bs >= 10),
        # 收藏
        ("初藏", "收藏 ≥ 5 句", fav >= 5),
        ("梗本收藏家", "收藏 ≥ 15 句", fav >= 15),
        ("梗本大师", "收藏 ≥ 30 句", fav >= 30),
        # 转换
        ("初次开腔", "累计转换 ≥ 20 句", cc >= 20),
        ("散装老手", "累计转换 ≥ 50 句", cc >= 50),
        ("翻译界天才", "累计转换 ≥ 100 句", cc >= 100),
        # 打卡
        ("初来乍到", "连续打卡 ≥ 1 天", streak >= 1),
        ("坚持一周", "连续打卡 ≥ 7 天", streak >= 7),
        ("月度达人", "连续打卡 ≥ 30 天", streak >= 30),
        # 背词
        ("初识单词", "词汇测验 ≥ 10 题", v_total >= 10),
        ("刷题能手", "词汇测验 ≥ 50 题", v_total >= 50),
        ("词汇达人", "词汇测验 ≥ 150 题", v_total >= 150),
        ("小有积累", "已掌握 ≥ 10 词", known >= 10),
        ("词汇大师", "已掌握 ≥ 30 词", known >= 30),
    ]
    unlocked = sum(1 for _, _, ok in badges if ok)
    return badges, unlocked, stats
