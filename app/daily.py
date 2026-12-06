# -*- coding: utf-8 -*-
"""每日一句：随机抽取节目名场面 / 常用梗，附对照与朗读"""
import random

from quiz import BANK

# 节目名场面（来自《现在就出发》接力英语猜词公开名场面的谐音短语）
SCENES = [
    ("好了伤疤忘了疼", "Hold son but wanna ten"),
    ("玩得好开心呀", "One day how kind sin yeah"),
    ("体面", "Body face"),
    ("我", "Wall"),
    ("幸灾乐祸", "Happy help help"),
    ("瘦腰郎君", "Skinny belt"),
    ("体面（合唱版）", "Body face a song"),
]

_POOL = SCENES + BANK


def daily():
    """随机返回一句 (中文, 散装英文)。"""
    return random.choice(_POOL)
