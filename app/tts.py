# -*- coding: utf-8 -*-
"""Windows SAPI5 语音朗读，后台线程执行避免阻塞界面"""
import threading

try:
    import win32com.client as win32com
    _SAPI_AVAILABLE = True
except Exception:
    _SAPI_AVAILABLE = False

_voice_lock = threading.Lock()


def _pick_voice(spvoice, lang: str):
    """按语种挑选最合适的声音；找不到则返回默认声音。"""
    try:
        voices = spvoice.GetVoices()
        want = "Chinese" if lang == "zh" else "English"
        for i in range(voices.Count):
            desc = voices.Item(i).GetDescription()
            if want.lower() in desc.lower():
                return voices.Item(i)
    except Exception:
        pass
    return None


def speak(text: str, lang: str = "en"):
    """朗读文本。lang: 'en' 英文标准音 / 'zh' 中文原音。"""
    if not text or not _SAPI_AVAILABLE:
        return

    def _run():
        with _voice_lock:
            try:
                voice = win32com.Dispatch("SAPI.SpVoice")
                v = _pick_voice(voice, lang)
                if v is not None:
                    voice.Voice = v
                voice.Speak(text, 0)
            except Exception:
                pass

    threading.Thread(target=_run, daemon=True).start()
