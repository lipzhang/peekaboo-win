"""核心协调器 - 统一管理所有能力"""

import os
import time
import json
from typing import Optional, List
from pathlib import Path

from .screenshot import capture_screen, capture_window
from .ui import find_element, find_elements, get_all_elements, UIElement
from .mouse import click, double_click, right_click, move_to, scroll
from .keyboard import type_text, press_key, hotkey
from .window import get_windows, focus_window, get_active_window, WindowInfo


class Peekaboo:
    """
    Windows版Peekaboo - AI视觉-动作系统
    
    用法:
        p = Peekaboo()
        p.screenshot()                    # 截屏
        elements = p.scan()               # 扫描UI元素
        p.click_element("登录按钮")        # 点击元素
        p.type("Hello World")            # 输入文本
    """
    
    def __init__(self, workspace: str = None):
        self.workspace = workspace or str(Path.home() / "peekaboo_workspace")
        os.makedirs(self.workspace, exist_ok=True)
        os.makedirs(os.path.join(self.workspace, "screenshots"), exist_ok=True)
        os.makedirs(os.path.join(self.workspace, "logs"), exist_ok=True)
    
    # ── 视觉能力（眼睛） ──
    
    def screenshot(self, output: str = None, region: tuple = None) -> str:
        """截取屏幕，返回图片路径"""
        if not output:
            ts = int(time.time() * 1000)
            output = os.path.join(self.workspace, "screenshots", f"screenshot_{ts}.png")
        return capture_screen(output, region)
    
    def screenshot_window(self, title: str = None, output: str = None) -> str:
        """截取指定窗口"""
        if not output:
            ts = int(time.time() * 1000)
            output = os.path.join(self.workspace, "screenshots", f"window_{ts}.png")
        return capture_window(title, output)
    
    def scan(self, window_title: str = None) -> List[UIElement]:
        """扫描当前屏幕/窗口的所有UI元素"""
        return get_all_elements(window_title)
    
    def find(self, name: str = None, control_type: str = None, 
             window_title: str = None) -> Optional[UIElement]:
        """查找单个UI元素"""
        return find_element(name, control_type, window_title)
    
    def find_all(self, name: str = None, control_type: str = None,
                 window_title: str = None) -> List[UIElement]:
        """查找所有匹配的UI元素"""
        return find_elements(name, control_type, window_title)
    
    # ── 动作能力（手） ──
    
    def click_element(self, element: UIElement = None, name: str = None):
        """点击UI元素"""
        if element is None and name:
            element = self.find(name=name)
        if element:
            x, y = element.center
            click(x, y)
            time.sleep(0.2)
    
    def double_click_element(self, element: UIElement = None, name: str = None):
        """双击UI元素"""
        if element is None and name:
            element = self.find(name=name)
        if element:
            x, y = element.center
            double_click(x, y)
    
    def right_click_element(self, element: UIElement = None, name: str = None):
        """右键点击UI元素"""
        if element is None and name:
            element = self.find(name=name)
        if element:
            x, y = element.center
            right_click(x, y)
    
    def click_at(self, x: int, y: int):
        """点击指定坐标"""
        click(x, y)
    
    def type(self, text: str, language: str = "zh"):
        """输入文本"""
        type_text(text, language=language)
    
    def press(self, key: str):
        """按下按键"""
        press_key(key)
    
    def hotkey(self, *keys):
        """组合键"""
        hotkey(*keys)
    
    def scroll(self, clicks: int):
        """滚动"""
        scroll(clicks)
    
    # ── 窗口管理 ──
    
    def list_windows(self) -> List[WindowInfo]:
        """列出所有窗口"""
        return get_windows()
    
    def focus(self, title: str) -> bool:
        """聚焦到窗口"""
        return focus_window(title)
    
    def active_window(self) -> Optional[WindowInfo]:
        """获取当前活动窗口"""
        return get_active_window()
    
    # ── 组合工作流 ──
    
    def describe_screen(self, window_title: str = None) -> dict:
        """
        描述当前屏幕状态 - AI的"视觉理解"
        
        Returns:
            {
                "active_window": {...},
                "elements": [...],
                "element_count": N,
                "screenshot_path": "..."
            }
        """
        active = self.active_window()
        elements = self.scan(window_title)
        screenshot_path = self.screenshot()
        
        return {
            "active_window": {
                "title": active.title if active else "",
                "class": active.class_name if active else "",
                "size": f"{active.width}x{active.height}" if active else "",
            },
            "elements": [
                {
                    "name": e.name,
                    "type": e.control_type,
                    "pos": f"({e.x},{e.y})",
                    "size": f"{e.width}x{e.height}",
                    "center": e.center,
                }
                for e in elements[:50]  # 限制数量
            ],
            "element_count": len(elements),
            "screenshot_path": screenshot_path,
        }
    
    def execute(self, action: str, target: str = None, value: str = None):
        """
        执行自然语言动作（简化版）
        
        支持的动作:
            click <目标>     - 点击
            type <文本>      - 输入
            press <按键>     - 按键
            hotkey <组合>    - 组合键
            scroll <方向>    - 滚动
            focus <窗口>     - 聚焦窗口
            scan            - 扫描屏幕
            screenshot      - 截屏
        """
        action = action.lower().strip()
        
        if action == "click" and target:
            element = self.find(name=target)
            if element:
                self.click_element(element)
                return f"已点击: {element.name}"
            return f"未找到: {target}"
        
        elif action == "type" and value:
            self.type(value)
            return f"已输入: {value}"
        
        elif action == "press" and target:
            self.press(target)
            return f"已按下: {target}"
        
        elif action == "hotkey" and target:
            keys = target.split("+")
            self.hotkey(*keys)
            return f"已执行组合键: {target}"
        
        elif action == "scroll":
            clicks = int(value) if value else -3
            self.scroll(clicks)
            return f"已滚动: {clicks}"
        
        elif action == "focus" and target:
            success = self.focus(target)
            return f"{'已聚焦' if success else '未找到'}: {target}"
        
        elif action == "scan":
            result = self.describe_screen()
            return f"发现 {result['element_count']} 个UI元素"
        
        elif action == "screenshot":
            path = self.screenshot()
            return f"截屏保存: {path}"
        
        else:
            return f"未知动作: {action}"
    
    def log(self, message: str, level: str = "info"):
        """记录日志"""
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        log_file = os.path.join(self.workspace, "logs", f"{time.strftime('%Y-%m-%d')}.log")
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] [{level}] {message}\n")
