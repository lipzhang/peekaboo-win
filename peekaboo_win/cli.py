"""CLI接口 - 命令行使用peekaboo-win"""

import sys
import json
import argparse
from .core import Peekaboo


def main():
    parser = argparse.ArgumentParser(
        description="peekaboo-win: Windows版AI视觉-动作系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  peekaboo screenshot                    # 截屏
  peekaboo scan                          # 扫描UI元素
  peekaboo find "登录"                   # 查找元素
  peekaboo click "登录按钮"              # 点击元素
  peekaboo type "Hello"                  # 输入文本
  peekaboo focus "Chrome"               # 聚焦窗口
  peekaboo describe                      # 描述当前屏幕
        """,
    )
    
    subparsers = parser.add_subparsers(dest="command", help="命令")
    
    # screenshot
    subparsers.add_parser("screenshot", help="截取屏幕")
    
    # scan
    scan_parser = subparsers.add_parser("scan", help="扫描UI元素")
    scan_parser.add_argument("--window", "-w", help="指定窗口")
    
    # find
    find_parser = subparsers.add_parser("find", help="查找UI元素")
    find_parser.add_argument("name", help="元素名称")
    find_parser.add_argument("--type", "-t", help="控件类型")
    
    # click
    click_parser = subparsers.add_parser("click", help="点击元素")
    click_parser.add_argument("name", help="元素名称")
    
    # type
    type_parser = subparsers.add_parser("type", help="输入文本")
    type_parser.add_argument("text", help="要输入的文本")
    
    # press
    press_parser = subparsers.add_parser("press", help="按键")
    press_parser.add_argument("key", help="按键名")
    
    # hotkey
    hotkey_parser = subparsers.add_parser("hotkey", help="组合键")
    hotkey_parser.add_argument("keys", help="按键组合，如 ctrl+c")
    
    # focus
    focus_parser = subparsers.add_parser("focus", help="聚焦窗口")
    focus_parser.add_argument("title", help="窗口标题")
    
    # windows
    subparsers.add_parser("windows", help="列出所有窗口")
    
    # describe
    desc_parser = subparsers.add_parser("describe", help="描述当前屏幕")
    desc_parser.add_argument("--window", "-w", help="指定窗口")
    
    # json output
    parser.add_argument("--json", "-j", action="store_true", help="JSON格式输出")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    p = Peekaboo()
    result = None
    
    if args.command == "screenshot":
        path = p.screenshot()
        result = {"action": "screenshot", "path": path}
        
    elif args.command == "scan":
        elements = p.scan(args.window)
        result = {
            "action": "scan",
            "count": len(elements),
            "elements": [{"name": e.name, "type": e.control_type, 
                         "pos": e.center, "size": f"{e.width}x{e.height}"} 
                        for e in elements[:30]],
        }
        
    elif args.command == "find":
        elem = p.find(name=args.name, control_type=args.type)
        if elem:
            result = {"action": "find", "found": True, 
                     "name": elem.name, "type": elem.control_type,
                     "pos": elem.center, "size": f"{elem.width}x{elem.height}"}
        else:
            result = {"action": "find", "found": False, "name": args.name}
        
    elif args.command == "click":
        msg = p.execute("click", target=args.name)
        result = {"action": "click", "message": msg}
        
    elif args.command == "type":
        p.type(args.text)
        result = {"action": "type", "text": args.text}
        
    elif args.command == "press":
        p.press(args.key)
        result = {"action": "press", "key": args.key}
        
    elif args.command == "hotkey":
        keys = args.keys.split("+")
        p.hotkey(*keys)
        result = {"action": "hotkey", "keys": keys}
        
    elif args.command == "focus":
        success = p.focus(args.title)
        result = {"action": "focus", "title": args.title, "success": success}
        
    elif args.command == "windows":
        windows = p.list_windows()
        result = {"action": "windows", "count": len(windows),
                 "windows": [{"title": w.title, "class": w.class_name,
                             "size": f"{w.width}x{w.height}"} for w in windows[:20]]}
        
    elif args.command == "describe":
        result = p.describe_screen(args.window)
    
    if result:
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            if "elements" in result:
                print(f"发现 {result['count']} 个UI元素:")
                for e in result["elements"]:
                    print(f"  [{e['type']}] {e['name']} @ {e['pos']} {e['size']}")
            elif "windows" in result:
                print(f"找到 {result['count']} 个窗口:")
                for w in result["windows"]:
                    print(f"  {w['title'][:40]} ({w['size']})")
            elif "message" in result:
                print(result["message"])
            elif "path" in result:
                print(f"截屏: {result['path']}")
            elif "found" in result:
                if result["found"]:
                    print(f"找到: {result['name']} [{result['type']}] @ {result['pos']}")
                else:
                    print(f"未找到: {result['name']}")


if __name__ == "__main__":
    main()
