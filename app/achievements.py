# -*- coding: utf-8 -*-
"""成就墙：按连胜、收藏数、转换条数解锁徽章"""
import store

# (徽章名, 解锁条件描述, 是否达成)
def evaluate():
    data = store.load()
    stats = data["stats"]
    fav = len(data["favorites"])
    bs = stats.get("best_streak", 0)
    cc = stats.get("convert_count", 0)

    badges = [
        # 连胜
        ("连胜新手", "历史最佳连胜 ≥ 3", bs >= 3),
        ("连胜达人", "历史最佳连胜 ≥ 5", bs >= 5),
        ("连胜王者", "历史最佳连胜 ≥ 10", bs >= 10),
        # 收藏
        ("初藏", "收藏 ≥ 5 句", fav >= 5),
        ("梗本收藏家", "收藏 ≥ 15 句", fav >= 15),
        ("梗本大师", "收藏 ≥ 30 句", fav >= 30),
        # 转换
        ("初次开腔", "累计转换 ≥ 20 句", cc >= 20),
        ("散装老手", "累计转换 ≥ 50 句", cc >= 50),
        ("翻译界天才", "累计转换 ≥ 100 句", cc >= 100),
    ]
    unlocked = sum(1 for _, _, ok in badges if ok)
    return badges, unlocked, stats
