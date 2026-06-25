"""AI视觉识别模块 - 让AI'看懂'屏幕"""

import os
import base64
import json
from typing import Optional, Dict, Any, List
from pathlib import Path

try:
    import requests
except ImportError:
    raise ImportError("需要安装requests: pip install requests")


class VisionAnalyzer:
    """
    AI视觉分析器 - 使用MiMo-V2.5分析屏幕截图
    
    用法:
        va = VisionAnalyzer()
        result = va.analyze_screenshot()
        print(result)
    """
    
    def __init__(self, api_key: str = None, base_url: str = None, model: str = None):
        """
        初始化视觉分析器
        
        Args:
            api_key: MiMo API Key
            base_url: API基础URL
            model: 模型名称
        """
        # 从环境变量或默认值读取配置
        self.api_key = api_key or os.getenv("MIMO_API_KEY")
        self.base_url = base_url or os.getenv("MIMO_BASE_URL", "https://api.xiaomimimo.com/v1")
        self.model = model or os.getenv("MIMO_VISION_MODEL", "mimo-v2.5")
        
        # 从auth.json读取配置（如果存在）
        if not self.api_key:
            # 检查多个可能的路径
            auth_paths = [
                Path.home() / ".mimocode" / "auth.json",
                Path("D:/mimocode-data/mimocode/auth.json"),
                Path("D:/mimocode-data/auth.json"),
            ]
            for auth_file in auth_paths:
                if auth_file.exists():
                    try:
                        with open(auth_file, "r", encoding="utf-8") as f:
                            auth = json.load(f)
                        if "xiaomi" in auth:
                            self.api_key = auth["xiaomi"].get("key")
                            self.base_url = auth["xiaomi"].get("metadata", {}).get("base_url", self.base_url)
                            break
                    except Exception:
                        continue
        
        if not self.api_key:
            raise ValueError("未找到API Key，请设置MIMO_API_KEY环境变量或配置auth.json")
    
    def encode_image(self, image_path: str) -> str:
        """
        将图片编码为base64
        
        Args:
            image_path: 图片路径
            
        Returns:
            base64编码的图片字符串
        """
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    
    def analyze_screenshot(self, screenshot_path: str = None, 
                          prompt: str = None,
                          detail: str = "high") -> Dict[str, Any]:
        """
        分析屏幕截图
        
        Args:
            screenshot_path: 截图路径，None则使用最新截图
            prompt: 自定义提示词
            detail: 详细程度 ("low", "high")
            
        Returns:
            分析结果字典
        """
        # 如果没有指定截图，使用describe_screen获取最新截图
        if not screenshot_path:
            from .core import Peekaboo
            p = Peekaboo()
            screenshot_path = p.screenshot()
        
        # 编码图片
        image_data = self.encode_image(screenshot_path)
        
        # 默认提示词
        if not prompt:
            prompt = """请分析这个屏幕截图，告诉我：
1. 当前显示的是什么应用/页面？
2. 屏幕上有哪些可交互的元素（按钮、输入框、链接等）？
3. 每个元素的大致位置（用坐标或相对位置描述）
4. 建议下一步操作

请用JSON格式返回，包含以下字段：
{
    "application": "应用名称",
    "page": "页面描述",
    "elements": [
        {
            "name": "元素名称",
            "type": "元素类型(button/input/link/text等)",
            "position": "位置描述",
            "action": "建议操作"
        }
    ],
    "suggestion": "下一步建议操作"
}"""
        
        # 调用API
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{image_data}",
                                "detail": detail
                            }
                        },
                        {
                            "type": "text",
                            "text": prompt
                        }
                    ]
                }
            ],
            "max_tokens": 4096
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            
            # 尝试解析JSON
            try:
                # 提取JSON部分（可能包含在markdown代码块中）
                json_str = content
                if "```json" in content:
                    json_str = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    # 处理不带语言标记的代码块
                    parts = content.split("```")
                    if len(parts) >= 3:
                        json_str = parts[1].strip()
                        # 如果第一部分不是JSON，尝试第二部分
                        if not json_str.startswith("{"):
                            json_str = parts[2].strip() if len(parts) > 2 else ""
                
                # 清理可能的前导/后导文本
                if json_str:
                    # 找到第一个 { 和最后一个 }
                    start = json_str.find("{")
                    end = json_str.rfind("}") + 1
                    if start >= 0 and end > start:
                        json_str = json_str[start:end]
                
                parsed = json.loads(json_str)
                parsed["_raw"] = content
                parsed["_screenshot"] = screenshot_path
                return parsed
            except json.JSONDecodeError:
                # 尝试修复截断的JSON
                try:
                    # 如果JSON被截断，尝试添加缺失的括号
                    if json_str and not json_str.endswith("}"):
                        # 尝试补全
                        fix_attempts = [
                            json_str + "}",
                            json_str + ']}',
                            json_str + ']}',
                        ]
                        for fix in fix_attempts:
                            try:
                                parsed = json.loads(fix)
                                parsed["_raw"] = content
                                parsed["_screenshot"] = screenshot_path
                                parsed["_truncated"] = True
                                return parsed
                            except json.JSONDecodeError:
                                continue
                except Exception:
                    pass
                
                # 如果所有修复都失败，返回原始文本
                return {
                    "_raw": content,
                    "_screenshot": screenshot_path,
                    "_parse_error": True
                }
        
        except requests.exceptions.RequestException as e:
            return {
                "_error": str(e),
                "_screenshot": screenshot_path
            }
    
    def find_element_by_description(self, description: str, 
                                   screenshot_path: str = None) -> Optional[Dict[str, Any]]:
        """
        根据描述查找元素
        
        Args:
            description: 元素描述（如"登录按钮"、"搜索框"）
            screenshot_path: 截图路径
            
        Returns:
            元素信息字典
        """
        prompt = f"""请在屏幕截图中找到"{description}"这个元素。

返回JSON格式：
{{
    "found": true/false,
    "element": {{
        "name": "元素名称",
        "type": "元素类型",
        "x": 像素x坐标,
        "y": 像素y坐标,
        "width": 宽度,
        "height": 高度
    }}
}}"""
        
        result = self.analyze_screenshot(screenshot_path, prompt)
        
        if result.get("found"):
            return result.get("element")
        return None
    
    def describe_screen(self, screenshot_path: str = None) -> str:
        """
        用自然语言描述屏幕内容
        
        Args:
            screenshot_path: 截图路径
            
        Returns:
            屏幕描述文本
        """
        prompt = "请用一段话简洁地描述这个屏幕截图的内容，包括当前应用、主要元素和可能的下一步操作。"
        
        result = self.analyze_screenshot(screenshot_path, prompt)
        return result.get("_raw", "无法描述屏幕内容")
    
    def suggest_action(self, goal: str, screenshot_path: str = None) -> Dict[str, Any]:
        """
        根据目标建议操作
        
        Args:
            goal: 用户目标（如"登录"、"搜索商品"）
            screenshot_path: 截图路径
            
        Returns:
            建议操作字典
        """
        prompt = f"""我的目标是"{goal}"。请分析当前屏幕并建议下一步操作。

返回JSON格式：
{{
    "current_state": "当前状态描述",
    "next_action": "建议的下一个操作",
    "target_element": {{
        "name": "目标元素名称",
        "type": "元素类型",
        "x": 像素x坐标,
        "y": 像素y坐标
    }},
    "reason": "为什么建议这个操作"
}}"""
        
        return self.analyze_screenshot(screenshot_path, prompt)


def create_vision_analyzer(**kwargs) -> VisionAnalyzer:
    """创建视觉分析器实例"""
    return VisionAnalyzer(**kwargs)
