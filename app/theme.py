# -*- coding: utf-8 -*-
"""深浅色主题配色表"""

LIGHT = {
    "bg": "#fff7f4", "card": "#ffffff", "brand": "#ff5a3c", "brand2": "#ff8a3d",
    "ink": "#2b2333", "sub": "#7a6f86", "line": "#f1e6e2", "soft": "#fff1ec",
    "input": "#fffdfc", "rowalt": "#fbf3f0", "weak": "#c98a1b",
}

DARK = {
    "bg": "#1f1a24", "card": "#2c2533", "brand": "#ff7a5c", "brand2": "#ff9a5c",
    "ink": "#f2ecf5", "sub": "#a89cb0", "line": "#3d3446", "soft": "#3a2f3a",
    "input": "#26202e", "rowalt": "#332b3b", "weak": "#e8b34b",
}


def colors(theme: str) -> dict:
    return DARK if theme == "dark" else LIGHT
