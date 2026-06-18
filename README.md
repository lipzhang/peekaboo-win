# peekaboo-win 🦞

**Windows版AI视觉-动作系统** —— Peekaboo的Windows移植

> 给AI装上"眼睛"和"手"，让它能看懂屏幕、操作电脑

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)](https://windows.com)

## 这是什么？

Peekaboo-win 是 [OpenClaw/Peekaboo](https://github.com/openclaw/Peekaboo) 的Windows移植版。原版只支持macOS，本项目让Windows用户也能拥有AI的"眼睛"和"手"。

**核心能力：**

| 能力 | 描述 | 对应模块 |
|------|------|----------|
| 👁️ 看 | 截屏、识别窗口、读取UI元素 | `screenshot`, `ui` |
| 🖱️ 点 | 鼠标点击、拖拽、滚动 | `mouse` |
| ⌨️ 打 | 键盘输入、组合键、快捷键 | `keyboard` |
| 🪟 管 | 窗口管理、聚焦、切换 | `window` |
| 🧠 想 | 自然语言动作执行 | `core` |

## 安装

```bash
# 克隆仓库
git clone https://github.com/user/peekaboo-win.git
cd peekaboo-win

# 安装依赖
pip install -r requirements.txt

# 安装包
pip install -e .
```

**系统要求：**
- Windows 10/11
- Python 3.8+
- 管理员权限（UI自动化需要）

## 快速开始

### Python API

```python
from peekaboo_win import Peekaboo

p = Peekaboo()

# 截屏
p.screenshot()

# 扫描UI元素
elements = p.scan()
for e in elements:
    print(f"[{e.control_type}] {e.name} @ {e.center}")

# 点击元素
p.click_element(name="登录")

# 输入文本
p.type("Hello World")

# 描述当前屏幕（给AI用）
state = p.describe_screen()
print(state)
```

### 命令行

```bash
# 截屏
peekaboo screenshot

# 扫描UI元素
peekaboo scan

# 查找元素
peekaboo find "登录按钮"

# 点击
peekaboo click "登录"

# 输入
peekaboo type "Hello"

# 聚焦窗口
peekaboo focus "Chrome"

# 描述屏幕（JSON输出）
peekaboo describe --json
```

## 架构

```
peekaboo_win/
├── __init__.py      # 包入口
├── core.py          # 核心协调器
├── screenshot.py    # 屏幕截图（PIL + mss）
├── ui.py            # UI元素检测（Windows UI Automation）
├── mouse.py         # 鼠标控制（pyautogui）
├── keyboard.py      # 键盘控制（pyautogui）
├── window.py        # 窗口管理（win32gui）
└── cli.py           # 命令行接口
```

## 与原版Peekaboo对比

| 特性 | Peekaboo (macOS) | peekaboo-win (Windows) |
|------|------------------|------------------------|
| 平台 | macOS | Windows 10/11 |
| 语言 | Swift | Python |
| 截屏 | macOS API | mss + PIL |
| UI识别 | Accessibility API | Windows UI Automation |
| 鼠标控制 | Core Graphics | pyautogui |
| 键盘控制 | CGEvent | pyautogui |
| 窗口管理 | NSWorkspace | win32gui |
| AI集成 | OpenClaw | 通用（可接入任何AI） |

## 与Browserbase Skills对比

| 特性 | peekaboo-win | Browserbase Skills |
|------|-------------|-------------------|
| 成本 | **免费开源** | 需要API Key（付费） |
| 运行位置 | 本地 | 云端 |
| 响应速度 | 快（本地） | 慢（网络延迟） |
| 验证码 | 需自己处理 | 内置求解 |
| 反检测 | 无 | 有 |
| 隐私 | 数据不出本地 | 数据上云 |

## 贡献

欢迎提交Issue和PR！

## License

MIT License - 基于 [OpenClaw/Peekaboo](https://github.com/openclaw/Peekaboo) 移植
