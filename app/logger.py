# -*- coding: utf-8 -*-
"""异常与运行日志：落到 %APPDATA%/BanJiangConverter/logs/app.log"""
import os
import logging
import traceback

APP_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "BanJiangConverter")
LOG_DIR = os.path.join(APP_DIR, "logs")
LOG_PATH = os.path.join(LOG_DIR, "app.log")

_logger = None


def _ensure():
    os.makedirs(LOG_DIR, exist_ok=True)


def get_logger() -> logging.Logger:
    global _logger
    if _logger is not None:
        return _logger
    _ensure()
    logger = logging.getLogger("banjiang")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        fh = logging.FileHandler(LOG_PATH, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
        logger.addHandler(fh)
    _logger = logger
    return logger


def info(msg: str):
    try:
        get_logger().info(msg)
    except Exception:
        pass


def warn(msg: str):
    try:
        get_logger().warning(msg)
    except Exception:
        pass


def exception(exc: Exception, context: str = ""):
    """记录异常堆栈，便于后续排错。"""
    try:
        logger = get_logger()
        logger.error("%s\n%s", context, traceback.format_exc())
    except Exception:
        pass
