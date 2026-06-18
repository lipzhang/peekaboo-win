"""键盘控制模块 - AI的"手"（键盘部分）"""

import time

try:
    import pyautogui
except ImportError:
    raise ImportError("需要安装pyautogui: pip install pyautogui")

pyautogui.PAUSE = 0.05


def type_text(text: str, interval: float = 0.02, language: str = None):
    """
    输入文本
    
    Args:
        text: 要输入的文本
        interval: 字符间隔
        language: 语言（用于中文输入）
    """
    if language == "zh" or any('\u4e00' <= c <= '\u9fff' for c in text):
        # 中文输入 - 使用剪贴板
        import pyperclip
        pyperclip.copy(text)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.1)
    else:
        pyautogui.typewrite(text, interval=interval)


def press_key(key: str, presses: int = 1, interval: float = 0.05):
    """
    按下按键
    
    Args:
        key: 按键名（enter, tab, esc, space等）
        presses: 按下次数
        interval: 按键间隔
    """
    pyautogui.press(key, presses=presses, interval=interval)


def hotkey(*keys):
    """
    组合键
    
    Args:
        keys: 按键组合，如 hotkey("ctrl", "c")
    """
    pyautogui.hotkey(*keys)


def key_down(key: str):
    """按下并保持"""
    pyautogui.keyDown(key)


def key_up(key: str):
    """释放按键"""
    pyautogui.keyUp(key)
