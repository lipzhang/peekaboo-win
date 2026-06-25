"""核心协调器 - 统一管理所有能力"""

import os
import time
import json
from typing import Optional, List, Dict, Any
from pathlib import Path

from .screenshot import capture_screen, capture_window
from .ui import find_element, find_elements, get_all_elements, UIElement
from .mouse import click, double_click, right_click, move_to, scroll
from .keyboard import type_text, press_key, hotkey
from .window import get_windows, focus_window, get_active_window, WindowInfo

# 延迟导入vision模块，避免循环导入
_vision_analyzer = None


class Peekaboo:
    """
    Windows版Peekaboo - AI视觉-动作系统
    
    用法:
        p = Peekaboo()
        p.screenshot()                    # 截屏
        elements = p.scan()               # 扫描UI元素
        p.click_element("登录按钮")        # 点击元素
        p.type("Hello World")            # 输入文本
        p.analyze()                       # AI分析屏幕
        p.click_by_ai("登录按钮")         # AI识别并点击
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
    
    # ── AI视觉能力 ──
    
    def _get_vision_analyzer(self):
        """获取视觉分析器实例（延迟初始化）"""
        global _vision_analyzer
        if _vision_analyzer is None:
            from .vision import VisionAnalyzer
            _vision_analyzer = VisionAnalyzer()
        return _vision_analyzer
    
    def analyze(self, screenshot_path: str = None, prompt: str = None) -> Dict[str, Any]:
        """
        AI分析屏幕截图
        
        Args:
            screenshot_path: 截图路径，None则使用最新截图
            prompt: 自定义提示词
            
        Returns:
            AI分析结果字典
        """
        va = self._get_vision_analyzer()
        return va.analyze_screenshot(screenshot_path, prompt)
    
    def find_by_ai(self, description: str, screenshot_path: str = None) -> Optional[Dict[str, Any]]:
        """
        AI识别元素位置
        
        Args:
            description: 元素描述（如"登录按钮"）
            screenshot_path: 截图路径
            
        Returns:
            元素信息字典，包含x, y坐标
        """
        va = self._get_vision_analyzer()
        return va.find_element_by_description(description, screenshot_path)
    
    def describe(self, screenshot_path: str = None) -> str:
        """
        AI描述屏幕内容
        
        Args:
            screenshot_path: 截图路径
            
        Returns:
            屏幕描述文本
        """
        va = self._get_vision_analyzer()
        return va.describe_screen(screenshot_path)
    
    def suggest(self, goal: str, screenshot_path: str = None) -> Dict[str, Any]:
        """
        AI建议下一步操作
        
        Args:
            goal: 用户目标
            screenshot_path: 截图路径
            
        Returns:
            建议操作字典
        """
        va = self._get_vision_analyzer()
        return va.suggest_action(goal, screenshot_path)
    
    def click_by_ai(self, description: str) -> bool:
        """
        AI识别并点击元素
        
        Args:
            description: 元素描述（如"登录按钮"）
            
        Returns:
            是否成功点击
        """
        element = self.find_by_ai(description)
        if element and element.get("x") is not None and element.get("y") is not None:
            x = element["x"]
            y = element["y"]
            # 如果有宽高，点击中心
            if element.get("width") and element.get("height"):
                x += element["width"] // 2
                y += element["height"] // 2
            click(x, y)
            return True
        return False
    
    def type_by_ai(self, description: str, text: str) -> bool:
        """
        AI识别输入框并输入文本
        
        Args:
            description: 输入框描述
            text: 要输入的文本
            
        Returns:
            是否成功输入
        """
        element = self.find_by_ai(description)
        if element and element.get("x") is not None and element.get("y") is not None:
            x = element["x"]
            y = element["y"]
            if element.get("width") and element.get("height"):
                x += element["width"] // 2
                y += element["height"] // 2
            click(x, y)
            time.sleep(0.2)
            type_text(text)
            return True
        return False
    
    def execute_goal(self, goal: str) -> Dict[str, Any]:
        """
        AI根据目标自动执行操作
        
        Args:
            goal: 用户目标（如"登录"、"搜索商品"）
            
        Returns:
            执行结果字典
        """
        # 截图
        screenshot_path = self.screenshot()
        
        # AI分析并建议
        suggestion = self.suggest(goal, screenshot_path)
        
        # 执行建议的操作
        result = {
            "goal": goal,
            "suggestion": suggestion,
            "executed": False
        }
        
        if suggestion.get("next_action"):
            action = suggestion["next_action"].lower()
            target = suggestion.get("target_element")
            
            if "click" in action and target:
                x = target.get("x", 0)
                y = target.get("y", 0)
                if target.get("width") and target.get("height"):
                    x += target["width"] // 2
                    y += target["height"] // 2
                click(x, y)
                result["executed"] = True
                result["action"] = f"click at ({x}, {y})"
            elif "type" in action or "input" in action:
                # 如果建议输入，但没有指定文本，返回建议
                result["needs_input"] = True
        
        return result
    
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
