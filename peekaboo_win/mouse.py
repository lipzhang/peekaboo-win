"""鼠标控制模块 - AI的"手"（鼠标部分）"""

import time
import platform

try:
    import pyautogui
except ImportError:
    raise ImportError("需要安装pyautogui: pip install pyautogui")

# 安全设置
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1


def click(x: int, y: int, button: str = "left", clicks: int = 1, interval: float = 0.1):
    """
    点击指定位置
    
    Args:
        x, y: 屏幕坐标
        button: "left", "right", "middle"
        clicks: 点击次数
        interval: 双击间隔
    """
    pyautogui.click(x, y, clicks=clicks, interval=interval, button=button)


def double_click(x: int, y: int):
    """双击"""
    pyautogui.doubleClick(x, y)


def right_click(x: int, y: int):
    """右键点击"""
    pyautogui.rightClick(x, y)


def move_to(x: int, y: int, duration: float = 0.3):
    """移动鼠标"""
    pyautogui.moveTo(x, y, duration=duration)


def drag(start_x: int, start_y: int, end_x: int, end_y: int, duration: float = 0.5):
    """拖拽"""
    pyautogui.moveTo(start_x, start_y)
    pyautogui.drag(end_x - start_x, end_y - start_y, duration=duration)


def scroll(clicks: int, x: int = None, y: int = None):
    """滚动鼠标滚轮"""
    pyautogui.scroll(clicks, x, y)


def get_position() -> tuple:
    """获取当前鼠标位置"""
    pos = pyautogui.position()
    return (pos.x, pos.y)
