"""UI元素检测模块 - AI识别界面结构"""

import time
from dataclasses import dataclass
from typing import List, Optional

try:
    import uiautomation as auto
except ImportError:
    raise ImportError("需要安装uiautomation: pip install uiautomation")


@dataclass
class UIElement:
    """UI元素信息"""
    name: str
    control_type: str
    x: int
    y: int
    width: int
    height: int
    is_enabled: bool = True
    children_count: int = 0
    
    @property
    def center(self) -> tuple:
        return (self.x + self.width // 2, self.y + self.height // 2)
    
    @property
    def rect(self) -> tuple:
        return (self.x, self.y, self.x + self.width, self.y + self.height)
    
    def __str__(self):
        return f"[{self.control_type}] {self.name} @ ({self.x},{self.y}) {self.width}x{self.height}"


def find_element(name: str = None, control_type: str = None, 
                 window_title: str = None, timeout: float = 5) -> Optional[UIElement]:
    """
    查找单个UI元素
    
    Args:
        name: 元素名称（模糊匹配）
        control_type: 控件类型（Button, Edit, Text等）
        window_title: 所属窗口标题
        timeout: 超时时间（秒）
    
    Returns:
        UIElement 或 None
    """
    start = time.time()
    while time.time() - start < timeout:
        try:
            if window_title:
                window = auto.WindowControl(searchDepth=1, Name=window_title)
                if not window.Exists(maxSearchSeconds=1):
                    window = auto.WindowControl(searchDepth=1, NameRe=f".*{window_title}.*")
                    if not window.Exists(maxSearchSeconds=1):
                        continue
            else:
                window = auto.GetRootControl()
            
            search_params = {}
            if name:
                search_params["Name"] = name
            if control_type:
                search_params["ControlType"] = control_type
            
            if search_params:
                element = window.Control(**search_params)
            else:
                element = window
            
            if element.Exists(maxSearchSeconds=1):
                rect = element.BoundingRectangle
                if rect:
                    return UIElement(
                        name=element.Name or "",
                        control_type=element.ControlTypeName,
                        x=rect.left,
                        y=rect.top,
                        width=rect.width(),
                        height=rect.height(),
                        is_enabled=element.IsEnabled,
                        children_count=element.GetChildrenCount(),
                    )
        except Exception:
            pass
        time.sleep(0.5)
    
    return None


def find_elements(name: str = None, control_type: str = None,
                  window_title: str = None) -> List[UIElement]:
    """
    查找所有匹配的UI元素
    """
    results = []
    try:
        if window_title:
            window = auto.WindowControl(searchDepth=1, NameRe=f".*{window_title}.*")
            if not window.Exists(maxSearchSeconds=2):
                return results
        else:
            window = auto.GetRootControl()
        
        search_params = {}
        if name:
            search_params["Name"] = name
        if control_type:
            search_params["ControlType"] = control_type
        
        elements = window.GetChildren()
        for elem in elements:
            try:
                if search_params:
                    match = True
                    if "Name" in search_params and search_params["Name"].lower() not in (elem.Name or "").lower():
                        match = False
                    if "ControlType" in search_params and search_params["ControlType"] not in elem.ControlTypeName:
                        match = False
                    if not match:
                        continue
                
                rect = elem.BoundingRectangle
                if rect:
                    results.append(UIElement(
                        name=elem.Name or "",
                        control_type=elem.ControlTypeName,
                        x=rect.left,
                        y=rect.top,
                        width=rect.width(),
                        height=rect.height(),
                        is_enabled=elem.IsEnabled,
                    ))
            except Exception:
                continue
    except Exception:
        pass
    
    return results


def get_all_elements(window_title: str = None) -> List[UIElement]:
    """
    获取窗口内所有UI元素（树形遍历）
    """
    results = []
    
    def traverse(element, depth=0):
        if depth > 5:  # 限制深度
            return
        try:
            rect = element.BoundingRectangle
            if rect and rect.width() > 0 and rect.height() > 0:
                results.append(UIElement(
                    name=element.Name or "",
                    control_type=element.ControlTypeName,
                    x=rect.left,
                    y=rect.top,
                    width=rect.width(),
                    height=rect.height(),
                    is_enabled=element.IsEnabled,
                ))
            for child in element.GetChildren():
                traverse(child, depth + 1)
        except Exception:
            pass
    
    try:
        if window_title:
            window = auto.WindowControl(searchDepth=1, NameRe=f".*{window_title}.*")
            if window.Exists(maxSearchSeconds=2):
                traverse(window)
        else:
            traverse(auto.GetForegroundWindow())
    except Exception:
        pass
    
    return results


def get_element_text(element: UIElement) -> str:
    """获取元素的文本内容"""
    try:
        ctrl = auto.ControlFromPoint(element.center[0], element.center[1])
        if ctrl:
            return ctrl.Name or ctrl.GetValuePattern().Value if ctrl.GetValuePattern() else ""
    except Exception:
        pass
    return ""
