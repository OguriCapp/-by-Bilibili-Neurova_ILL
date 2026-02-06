"""
Interception 驱动 Python 包装器
需要 interception.dll 在当前目录或系统路径中
"""

import ctypes
import os
import sys
from ctypes import wintypes

# 常量定义
INTERCEPTION_MOUSE_MOVE_RELATIVE = 0x000
INTERCEPTION_MOUSE_MOVE_ABSOLUTE = 0x001
INTERCEPTION_MOUSE_VIRTUAL_DESKTOP = 0x002
INTERCEPTION_MOUSE_ATTRIBUTES_CHANGED = 0x004
INTERCEPTION_MOUSE_MOVE_NOCOALESCE = 0x008
INTERCEPTION_MOUSE_TERMSRV_SRC_SHADOW = 0x100

INTERCEPTION_MOUSE_LEFT_BUTTON_DOWN = 0x001
INTERCEPTION_MOUSE_LEFT_BUTTON_UP = 0x002
INTERCEPTION_MOUSE_RIGHT_BUTTON_DOWN = 0x004
INTERCEPTION_MOUSE_RIGHT_BUTTON_UP = 0x008
INTERCEPTION_MOUSE_MIDDLE_BUTTON_DOWN = 0x010
INTERCEPTION_MOUSE_MIDDLE_BUTTON_UP = 0x020

INTERCEPTION_FILTER_MOUSE_NONE = 0x0000
INTERCEPTION_FILTER_MOUSE_ALL = 0xFFFF

INTERCEPTION_FILTER_KEYBOARD_NONE = 0x0000
INTERCEPTION_FILTER_KEYBOARD_ALL = 0xFFFF

# 结构体定义
class InterceptionMouseStroke(ctypes.Structure):
    _fields_ = [
        ('state', ctypes.c_ushort),
        ('flags', ctypes.c_ushort),
        ('rolling', ctypes.c_short),
        ('x', ctypes.c_int),
        ('y', ctypes.c_int),
        ('information', ctypes.c_uint)
    ]

class InterceptionKeyStroke(ctypes.Structure):
    _fields_ = [
        ('code', ctypes.c_ushort),
        ('state', ctypes.c_ushort),
        ('information', ctypes.c_uint)
    ]

class InterceptionStroke(ctypes.Union):
    _fields_ = [
        ('mouse', InterceptionMouseStroke),
        ('key', InterceptionKeyStroke)
    ]

class InterceptionWrapper:
    def __init__(self):
        # 确定 DLL 路径
        if getattr(sys, 'frozen', False):
            # 打包环境：DLL 在 EXE 同级目录 (外置资源模式)
            base_path = os.path.dirname(sys.executable)
        else:
            # 开发环境
            base_path = os.path.dirname(os.path.abspath(__file__))
            
        self._dll_path = os.path.join(base_path, "interception.dll")
        self._context = None
        self._is_loaded = False
        
        # 尝试加载 DLL
        try:
            # Python 3.8+ 需要显式添加 DLL 目录
            if getattr(sys, 'frozen', False):
                # 外置模式下，DLL 在 exe 旁边，需要把 exe 所在目录加入 DLL 搜索路径
                # 否则 LoadLibrary 可能找不到依赖
                if hasattr(os, 'add_dll_directory'):
                     os.add_dll_directory(base_path)
            else:
                dll_dir = os.path.dirname(self._dll_path)
                if hasattr(os, 'add_dll_directory'):
                    os.add_dll_directory(dll_dir)
                
            if os.path.exists(self._dll_path):
                self._dll = ctypes.cdll.LoadLibrary(self._dll_path)
            else:
                # 尝试从系统路径加载
                self._dll = ctypes.cdll.LoadLibrary("interception.dll")
            
            self._setup_functions()
            self._context = self._dll.interception_create_context()
            self._is_loaded = True
            print("Interception DLL loaded successfully")
        except Exception as e:
            print(f"Failed to load interception.dll: {e}")
            self._is_loaded = False
    
    def _setup_functions(self):
        """配置 C 函数签名"""
        self._dll.interception_create_context.restype = ctypes.c_void_p
        self._dll.interception_destroy_context.argtypes = [ctypes.c_void_p]
        
        self._dll.interception_send.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(InterceptionStroke), ctypes.c_uint]
        self._dll.interception_send.restype = ctypes.c_int
        
        self._dll.interception_set_filter.argtypes = [ctypes.c_void_p, ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int), ctypes.c_ushort]
        
    def is_available(self):
        return self._is_loaded and self._context is not None
        
    def close(self):
        if self._context:
            try:
                self._dll.interception_destroy_context(self._context)
            except Exception:
                pass
            self._context = None

    def move_to(self, x, y, screen_width, screen_height):
        """移动鼠标到绝对坐标"""
        if not self.is_available():
            return
            
        stroke = InterceptionStroke()
        stroke.mouse.flags = INTERCEPTION_MOUSE_MOVE_ABSOLUTE
        # 转换坐标到 0-65535 范围
        # 移除 +1 防止溢出 (65535 + 1 = 65536 -> 0x10000 溢出)
        stroke.mouse.x = int((x * 65535) / screen_width)
        stroke.mouse.y = int((y * 65535) / screen_height)
        stroke.mouse.state = 0
        
        # 发送输入到第一个鼠标设备 (通常从 1 => 10 是键盘, 11 => 20 是鼠标)
        # 简单暴力：发送给所有可能的鼠标设备，确保生效
        for i in range(11, 21):
            self._dll.interception_send(self._context, i, ctypes.byref(stroke), 1)

    def click(self, x, y, screen_width, screen_height, press=True, release=True):
        """执行点击操作"""
        if not self.is_available():
            return
            
        # 确保先移动到位
        self.move_to(x, y, screen_width, screen_height)
        
        # 使用相对坐标点击 (原地点击)，避免重复计算绝对坐标导致的微小偏移或重置
        if press:
            stroke_down = InterceptionStroke()
            stroke_down.mouse.flags = 0 # 0 = Relative
            stroke_down.mouse.x = 0
            stroke_down.mouse.y = 0
            stroke_down.mouse.state = INTERCEPTION_MOUSE_LEFT_BUTTON_DOWN
            
            for i in range(11, 21):
                self._dll.interception_send(self._context, i, ctypes.byref(stroke_down), 1)
            
        if release:
            stroke_up = InterceptionStroke()
            stroke_up.mouse.flags = 0 # 0 = Relative
            stroke_up.mouse.x = 0
            stroke_up.mouse.y = 0
            stroke_up.mouse.state = INTERCEPTION_MOUSE_LEFT_BUTTON_UP
            
            for i in range(11, 21):
                self._dll.interception_send(self._context, i, ctypes.byref(stroke_up), 1)

    def send_key(self, scan_code, is_down):
        """发送键盘按键 (驱动级)"""
        if not self.is_available():
            return
            
        stroke = InterceptionStroke()
        stroke.key.code = scan_code
        stroke.key.state = 0 if is_down else 1  # 0=Down, 1=Up
        stroke.key.information = 0
        
        # 发送输入到键盘设备 (通常从 1 到 10)
        # 发送给所有检测到的键盘设备，确保生效
        for i in range(1, 11):
            self._dll.interception_send(self._context, i, ctypes.byref(stroke), 1)
