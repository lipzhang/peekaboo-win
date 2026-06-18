"""窗口管理模块"""

import time
from dataclasses import dataclass
from typing import List, Optional

try:
    import win32gui
    import win32con
    import win32process
except ImportError:
    raise ImportError("需要安装pywin32: pip install pywin32")


@dataclass
class WindowInfo:
    """窗口信息"""
    hwnd: int
    title: str
    class_name: str
    x: int
    y: int
    width: int
    height: int
    is_visible: bool
    process_name: str = ""
    pid: int = 0


def get_windows(visible_only: bool = True) -> List[WindowInfo]:
    """
    获取所有窗口列表
    """
    results = []
    
    def callback(hwnd, _):
        if visible_only and not win32gui.IsWindowVisible(hwnd):
            return
        
        title = win32gui.GetWindowText(hwnd)
        if not title:
            return
        
        try:
            class_name = win32gui.GetClassName(hwnd)
            left, top, right, bottom = win32gui.GetWindowRect(hwnd)
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            
            results.append(WindowInfo(
                hwnd=hwnd,
                title=title,
                class_name=class_name,
                x=left,
                y=top,
                width=right - left,
                height=bottom - top,
                is_visible=win32gui.IsWindowVisible(hwnd),
                pid=pid,
            ))
        except Exception:
            pass
    
    win32gui.EnumWindows(callback, None)
    return results


def focus_window(window_title: str) -> bool:
    """
    聚焦到指定窗口
    """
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
    
    if hwnd:
        # 恢复窗口（如果最小化）
        if win32gui.IsIconic(hwnd):
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        # 置顶并聚焦
        win32gui.SetForegroundWindow(hwnd)
        time.sleep(0.2)
        return True
    return False


def get_active_window() -> Optional[WindowInfo]:
    """获取当前活动窗口"""
    hwnd = win32gui.GetForegroundWindow()
    if hwnd:
        title = win32gui.GetWindowText(hwnd)
        class_name = win32gui.GetClassName(hwnd)
        left, top, right, bottom = win32gui.GetWindowRect(hwnd)
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        
        return WindowInfo(
            hwnd=hwnd,
            title=title,
            class_name=class_name,
            x=left,
            y=top,
            width=right - left,
            height=bottom - top,
            is_visible=True,
            pid=pid,
        )
    return None


def minimize_window(window_title: str):
    """最小化窗口"""
    hwnd = win32gui.FindWindow(None, window_title)
    if hwnd:
        win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)


def maximize_window(window_title: str):
    """最大化窗口"""
    hwnd = win32gui.FindWindow(None, window_title)
    if hwnd:
        win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)


def close_window(window_title: str):
    """关闭窗口"""
    hwnd = win32gui.FindWindow(None, window_title)
    if hwnd:
        win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
