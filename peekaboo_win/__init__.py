"""peekaboo-win: Windows版AI视觉-动作系统，Peekaboo的Windows移植"""

__version__ = "0.1.0"
__author__ = "MiMo Code Agent"

from .core import Peekaboo
from .screenshot import capture_screen, capture_window
from .ui import find_element, find_elements, get_all_elements
from .mouse import click, double_click, right_click, move_to, drag
from .keyboard import type_text, press_key, hotkey
from .window import get_windows, focus_window, get_active_window

__all__ = [
    "Peekaboo",
    "capture_screen", "capture_window",
    "find_element", "find_elements", "get_all_elements",
    "click", "double_click", "right_click", "move_to", "drag",
    "type_text", "press_key", "hotkey",
    "get_windows", "focus_window", "get_active_window",
]
