"""屏幕截图模块 - AI的眼睛"""

import os
import io
import time
import base64
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    raise ImportError("需要安装Pillow: pip install Pillow")

try:
    import mss
    import mss.tools
except ImportError:
    raise ImportError("需要安装mss: pip install mss")


def capture_screen(output_path: str = None, region: tuple = None) -> str:
    """
    截取屏幕
    
    Args:
        output_path: 保存路径，None则返回base64
        region: (x, y, w, h) 截取区域，None则截全屏
    
    Returns:
        图片路径或base64字符串
    """
    with mss.mss() as sct:
        if region:
            monitor = {"top": region[1], "left": region[0], 
                       "width": region[2], "height": region[3]}
        else:
            monitor = sct.monitors[1]  # 主显示器
        
        screenshot = sct.grab(monitor)
        img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
        
        if output_path:
            os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
            img.save(output_path, "PNG")
            return output_path
        else:
            buffer = io.BytesIO()
            img.save(buffer, format="PNG")
            return base64.b64encode(buffer.getvalue()).decode()


def capture_window(window_title: str = None, output_path: str = None) -> str:
    """
    截取指定窗口
    
    Args:
        window_title: 窗口标题（模糊匹配），None则截取当前活动窗口
        output_path: 保存路径
    
    Returns:
        图片路径或base64字符串
    """
    import win32gui
    import win32ui
    import win32con
    
    if window_title:
        hwnd = win32gui.FindWindow(None, window_title)
        if not hwnd:
            # 模糊匹配
            def callback(h, results):
                if win32gui.IsWindowVisible(h):
                    title = win32gui.GetWindowText(h)
                    if window_title.lower() in title.lower():
                        results.append(h)
            results = []
            win32gui.EnumWindows(callback, results)
            hwnd = results[0] if results else None
        
        if not hwnd:
            raise ValueError(f"未找到窗口: {window_title}")
    else:
        hwnd = win32gui.GetForegroundWindow()
    
    # 获取窗口尺寸
    left, top, right, bottom = win32gui.GetWindowRect(hwnd)
    width = right - left
    height = bottom - top
    
    if width <= 0 or height <= 0:
        raise ValueError("窗口尺寸无效")
    
    # 截取窗口
    with mss.mss() as sct:
        monitor = {"top": top, "left": left, "width": width, "height": height}
        screenshot = sct.grab(monitor)
        img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
        
        if output_path:
            os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
            img.save(output_path, "PNG")
            return output_path
        else:
            buffer = io.BytesIO()
            img.save(buffer, format="PNG")
            return base64.b64encode(buffer.getvalue()).decode()


def get_screen_size() -> tuple:
    """获取屏幕分辨率"""
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        return (monitor["width"], monitor["height"])


def get_mouse_position() -> tuple:
    """获取当前鼠标位置"""
    import pyautogui
    return pyautogui.position()
