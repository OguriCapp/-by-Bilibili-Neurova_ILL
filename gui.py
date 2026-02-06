"""
图形界面模块
B站风格现代化UI设计 - 改进版
参考布局优化，增强方案管理功能
"""

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("Warning: Pillow (PIL) not found. Background images and icons may not load.")

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import threading
import time
import json
import os
import sys
from pathlib import Path

# Local imports
try:
    from mouse_controller import MouseController
    from config_manager import ConfigManager
    from floating_marker import FloatingMarker
except ImportError as e:
    print(f"Critical Error: Failed to import local modules: {e}")
    raise

class AnimatedButton(tk.Button):
    """带动画效果的按钮"""
    def __init__(self, parent, **kwargs):
        self.default_bg = kwargs.pop('bg', '#FB7299')
        self.hover_bg = kwargs.pop('hover_bg', '#FF85AD')
        self.active_bg = kwargs.pop('active_bg', '#E85A7F')
        
        super().__init__(parent, **kwargs)
        self.config(
            bg=self.default_bg,
            relief=tk.FLAT,
            cursor='hand2',
            borderwidth=0,
            highlightthickness=0
        )
        
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        self.bind('<Button-1>', self.on_click)
        self.bind('<ButtonRelease-1>', self.on_release)
    
    def on_enter(self, event):
        self.config(bg=self.hover_bg)
    
    def on_leave(self, event):
        self.config(bg=self.default_bg)
    
    def on_click(self, event):
        self.config(bg=self.active_bg)
    
    def on_release(self, event):
        self.config(bg=self.hover_bg)

class ToggleCheckButton(tk.Label):
    """自定义复选框按钮，提供更好的点击体验"""
    def __init__(self, parent, text, value=False, command=None, 
                 active_color='#FB7299', inactive_color='#F0F0F0',
                 active_fg='white', inactive_fg='#666666'):
        super().__init__(parent, text=text, font=('Microsoft YaHei UI', 9), cursor='hand2')
        self.value = value
        self.command = command
        self.active_color = active_color
        self.inactive_color = inactive_color
        self.active_fg = active_fg
        self.inactive_fg = inactive_fg
        
        self.config(relief=tk.FLAT, padx=10, pady=4)
        self.bind('<Button-1>', self.toggle)
        self.update_style()
        
    def toggle(self, event=None):
        self.value = not self.value
        self.update_style()
        if self.command:
            self.command()
            
    def update_style(self):
        if self.value:
            self.config(bg=self.active_color, fg=self.active_fg, text=f"✓ {self.cget('text').replace('✓ ', '').replace('  ', '')}")
        else:
            self.config(bg=self.inactive_color, fg=self.inactive_fg, text=f"  {self.cget('text').replace('✓ ', '').replace('  ', '')}")

    def get(self):
        return self.value
        
    def set(self, value):
        self.value = value
        self.update_style()

class StepItem:
    """步骤项控件"""
    def __init__(self, parent, step_index, step_data, on_update_callback, on_delete_callback):
        self.parent = parent
        self.step_index = step_index
        self.step_data = step_data
        self.on_update = on_update_callback
        self.on_delete = on_delete_callback
        
        self.frame = tk.Frame(parent, bg='#FAFAFA', relief=tk.FLAT, borderwidth=1, highlightthickness=0)
        self.frame.pack(fill=tk.X, padx=5, pady=3)
        
        # 延迟设置
        delay_frame = tk.Frame(self.frame, bg='#FAFAFA')
        delay_frame.pack(side=tk.LEFT, padx=5, pady=5)
        tk.Label(delay_frame, text="延迟:", font=('Microsoft YaHei UI', 9), bg='#FAFAFA', fg='#666666').pack(side=tk.LEFT)
        self.delay_var = tk.StringVar(value=str(step_data.get('delay', 1000)))
        delay_entry = tk.Entry(
            delay_frame,
            textvariable=self.delay_var,
            font=('Microsoft YaHei UI', 9),
            width=6,
            bg='white',
            fg='#333333',
            relief=tk.FLAT,
            borderwidth=1,
            highlightthickness=1,
            highlightbackground='#E5E5E6',
            highlightcolor='#FB7299'
        )
        delay_entry.pack(side=tk.LEFT, padx=5)
        delay_entry.bind('<FocusOut>', self.update_delay)
        delay_entry.bind('<Return>', self.update_delay)
        
        tk.Label(delay_frame, text="ms", font=('Microsoft YaHei UI', 9), bg='#FAFAFA', fg='#999999').pack(side=tk.LEFT)
        
        # Ctrl选项 - 使用新的ToggleCheckButton
        self.ctrl_btn = ToggleCheckButton(
            self.frame,
            text="Ctrl",
            value=(step_data.get('key') == 'ctrl'),
            command=self.update_ctrl
        )
        self.ctrl_btn.pack(side=tk.LEFT, padx=10)
        
        # 步骤编号
        step_label = tk.Label(
            self.frame,
            text=f"步骤 {step_index + 1}",
            font=('Microsoft YaHei UI', 9, 'bold'),
            bg='#FAFAFA',
            fg='#333333'
        )
        step_label.pack(side=tk.LEFT, padx=10, expand=True)
        
        # 启用选项 - 使用新的ToggleCheckButton
        self.enabled_btn = ToggleCheckButton(
            self.frame,
            text="启用",
            value=step_data.get('enabled', True),
            command=self.update_enabled,
            active_color='#4CAF50'
        )
        self.enabled_btn.pack(side=tk.LEFT, padx=5)
        
        # 删除按钮
        delete_btn = tk.Button(
            self.frame,
            text="×",
            font=('Microsoft YaHei UI', 12, 'bold'),
            fg='white',
            bg='#F44336',
            activebackground='#E53935',
            relief=tk.FLAT,
            cursor='hand2',
            width=3,
            command=self.delete_step
        )
        delete_btn.pack(side=tk.RIGHT, padx=5)
    
    def update_delay(self, event=None):
        try:
            delay = int(self.delay_var.get())
            if delay < 0:
                delay = 0
            self.delay_var.set(str(delay))
            if self.on_update:
                self.on_update(self.step_index, 'delay', delay)
        except ValueError:
            self.delay_var.set(str(self.step_data.get('delay', 1000)))
    
    def update_ctrl(self):
        key = 'ctrl' if self.ctrl_btn.get() else None
        if self.on_update:
            self.on_update(self.step_index, 'key', key)
    
    def update_enabled(self):
        if self.on_update:
            self.on_update(self.step_index, 'enabled', self.enabled_btn.get())
    
    def delete_step(self):
        if self.on_delete:
            self.on_delete(self.step_index)

class MainWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("终末地跨区域全自动转移助手 by B站-Neurova_ILL")
        
        # 设置9:16竖屏比例 - 更大的初始窗口
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # 设置更合理的初始尺寸（600宽度，约1067高度）
        target_width = 600
        target_height = int(target_width * 16 / 9)  # 9:16比例
        
        # 如果屏幕太小，则缩小窗口
        if target_height > screen_height * 0.9:
            target_height = int(screen_height * 0.9)
            target_width = int(target_height * 9 / 16)
        
        # 计算居中位置
        x_position = (screen_width - target_width) // 2
        y_position = (screen_height - target_height) // 2
        
        self.root.geometry(f"{target_width}x{target_height}+{x_position}+{y_position}")
        self.root.resizable(True, True)
        self.root.minsize(400, 711)  # 设置最小尺寸（保持9:16比例）
        
        # 图标相关 (兼容打包 外置资源模式)
        if getattr(sys, 'frozen', False):
            base_path = Path(sys.executable).parent
        else:
            base_path = Path(__file__).parent
            
        self.icon_folder = base_path / "icon"
        # self.icon_folder.mkdir(exist_ok=True) # 外置模式下不应自动创建空目录，应由打包保证存在
        
        # B站风格配色
        self.colors = {
            'bg_main': '#F4F4F5',
            'bg_card': '#FFFFFF',
            'bg_hover': '#F7F7F8',
            'accent': '#FB7299',
            'accent_hover': '#FF85AD',
            'accent_active': '#E85A7F',
            'text_primary': '#333333',
            'text_secondary': '#666666',
            'text_muted': '#999999',
            'border': '#E5E5E6',
            'success': '#00C853',
            'warning': '#FF9800',
            'danger': '#F44336',
        }
        
        self.root.configure(bg=self.colors['bg_main'])
        
        # 初始化控制器
        self.mouse_controller = MouseController()
        self.config_manager = ConfigManager()
        
        # 执行状态
        self.is_running = False
        self.is_paused = False
        self.stop_flag = False
        self.execution_thread = None
        
        # 当前方案数据
        self.current_steps = []
        self.current_loop_count = 1
        self.current_loop_interval = 1000
        self.current_stop_key = 'f9'
        self.loop_enabled = False
        
        # 浮动标记
        self.floating_markers = {}
        self.marker_positions = []
        self.recording_position = False
        self.record_with_ctrl = False
        
        # 步骤项控件
        self.step_items = []
        
        self.setup_ui()
        self.load_saved_schemes()
        # 延迟设置图标
        self.root.after(100, self.setup_icon)
        
    def setup_ui(self):
        """设置UI界面"""
        # 创建主滚动容器
        self.main_canvas = tk.Canvas(self.root, bg=self.colors['bg_main'], highlightthickness=0)
        self.main_scrollbar = tk.Scrollbar(self.root, orient="vertical", command=self.main_canvas.yview)
        
        # 主内容Frame
        self.main_container = tk.Frame(self.main_canvas, bg=self.colors['bg_main'])
        
        # 在Canvas中创建窗口
        self.canvas_window = self.main_canvas.create_window(
            (0, 0),
            window=self.main_container,
            anchor="nw"
        )
        
        # 配置滚动
        self.main_canvas.configure(yscrollcommand=self.main_scrollbar.set)
        
        # 布局
        self.main_scrollbar.pack(side="right", fill="y")
        self.main_canvas.pack(side="left", fill="both", expand=True)
        
        # 绑定事件
        self.main_container.bind("<Configure>", self._on_frame_configure)
        self.main_canvas.bind("<Configure>", self._on_canvas_configure)
        
        # 全局滚轮事件
        self.root.bind_all("<MouseWheel>", self._on_mousewheel)
        
        # 构建内容
        # 标题栏
        self.create_title_bar(self.main_container)
        
        # 全局控制区域
        self.create_global_control(self.main_container)
        
        # 步骤列表区域
        self.create_steps_list(self.main_container)
        
        # 方案管理区域
        self.create_scheme_management(self.main_container)

        # 底部版权申明
        footer_label = tk.Label(
            self.main_container,
            text="本软件仅供学习交流使用",
            font=('Microsoft YaHei UI', 8),
            fg=self.colors['text_muted'],
            bg=self.colors['bg_main']
        )
        footer_label.pack(pady=20)
        
        # 绑定全局键盘事件
        self.root.bind_all("<KeyPress-space>", self.on_space_press)
        # 强制获取焦点，确保绑定生效
        self.root.focus_force()

    def _on_frame_configure(self, event=None):
        """主内容区域大小改变时更新滚动区域"""
        self.main_canvas.configure(scrollregion=self.main_canvas.bbox("all"))
        
    def _on_canvas_configure(self, event):
        """Canvas大小改变时调整Frame宽度"""
        width = event.width
        self.main_canvas.itemconfigure(self.canvas_window, width=width)
        
    def _on_mousewheel(self, event):
        """全局滚轮事件处理"""
        # 获取鼠标当前位置
        x, y = self.root.winfo_pointerxy()
        widget = self.root.winfo_containing(x, y)
        
        # 检查是否在步骤列表的Canvas区域内
        if hasattr(self, 'steps_canvas') and self.steps_canvas:
            try:
                # 检查widget是否是steps_canvas或其子组件
                parent = widget
                while parent:
                    if parent == self.steps_canvas or parent == self.steps_scrollable_frame:
                        # 在步骤列表区域内，滚动步骤列表
                        self.steps_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
                        return
                    parent = parent.master
            except (AttributeError, tk.TclError):
                pass
        
        # 默认滚动主页面
        self.main_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")



        
    def create_title_bar(self, parent):
        """创建标题栏"""
        # 移除固定高度，允许自适应
        title_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 标题文字
        title_label = tk.Label(
            title_frame,
            text="终末地跨区域物资转移助手 by B站-Neurova_ILL",
            font=('Microsoft YaHei UI', 16, 'bold'),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_card'],
            wraplength=550,
            justify=tk.LEFT
        )
        title_label.pack(side=tk.TOP, anchor='w', padx=15, pady=(15, 5))
        
        # 状态提示 - 放在标题下方单起一行
        self.status_label = tk.Label(
            title_frame,
            text="● 就绪",
            font=('Microsoft YaHei UI', 10),
            fg=self.colors['success'],
            bg=self.colors['bg_card'],
            wraplength=400,  # 允许自动换行
            justify=tk.LEFT
        )
        self.status_label.pack(side=tk.TOP, anchor='w', padx=15, pady=(0, 15))
        
    def create_global_control(self, parent):
        """创建全局控制区域"""
        control_card = tk.Frame(parent, bg=self.colors['bg_card'], relief=tk.FLAT)
        control_card.pack(fill=tk.X, pady=(0, 10))
        
        # 标题
        title_label = tk.Label(
            control_card,
            text="全局参数控制",
            font=('Microsoft YaHei UI', 13, 'bold'),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_card']
        )
        title_label.pack(anchor='w', padx=15, pady=(15, 10))
        
        # 按钮区域
        btn_frame = tk.Frame(control_card, bg=self.colors['bg_card'])
        btn_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        # 记录位置按钮
        record_btn = AnimatedButton(
            btn_frame,
            text="📍 记录位置",
            font=('Microsoft YaHei UI', 10),
            fg='white',
            bg=self.colors['accent'],
            hover_bg=self.colors['accent_hover'],
            active_bg=self.colors['accent_active'],
            command=self.start_record_position
        )
        record_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        
        # 添加步骤按钮
        add_btn = AnimatedButton(
            btn_frame,
            text="+ 添加新步骤",
            font=('Microsoft YaHei UI', 10),
            fg='white',
            bg=self.colors['success'],
            hover_bg='#00D95A',
            active_bg='#00B248',
            command=self.add_new_step
        )
        add_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # 执行按钮
        self.execute_btn = AnimatedButton(
            btn_frame,
            text="▶ 执行所有步骤",
            font=('Microsoft YaHei UI', 10),
            fg='white',
            bg=self.colors['accent'],
            hover_bg=self.colors['accent_hover'],
            active_bg=self.colors['accent_active'],
            command=self.start_execution
        )
        self.execute_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # 停止按钮
        self.stop_btn = AnimatedButton(
            btn_frame,
            text="■ 强制停止",
            font=('Microsoft YaHei UI', 10),
            fg='white',
            bg=self.colors['danger'],
            hover_bg='#EF5350',
            active_bg='#E53935',
            command=self.force_stop,
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        
        # 循环设置区域
        loop_frame = tk.Frame(control_card, bg=self.colors['bg_card'])
        loop_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        # 循环执行复选框
        self.loop_var = tk.BooleanVar()
        loop_check = tk.Checkbutton(
            loop_frame,
            text="循环执行",
            font=('Microsoft YaHei UI', 10),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_card'],
            selectcolor=self.colors['bg_card'],
            activebackground=self.colors['bg_card'],
            variable=self.loop_var,
            command=lambda: setattr(self, 'loop_enabled', self.loop_var.get())
        )
        loop_check.pack(side=tk.LEFT, padx=(0, 15))
        
        # 循环次数
        tk.Label(loop_frame, text="循环次数:", font=('Microsoft YaHei UI', 9), bg=self.colors['bg_card'], fg=self.colors['text_secondary']).pack(side=tk.LEFT, padx=(0, 5))
        self.loop_count_var = tk.StringVar(value="1")
        loop_count_entry = tk.Entry(
            loop_frame,
            textvariable=self.loop_count_var,
            font=('Microsoft YaHei UI', 9),
            width=6,
            bg='white',
            fg=self.colors['text_primary'],
            relief=tk.FLAT,
            borderwidth=1,
            highlightthickness=1,
            highlightbackground=self.colors['border'],
            highlightcolor=self.colors['accent']
        )
        loop_count_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        # 循环间隔
        tk.Label(loop_frame, text="循环间隔(ms):", font=('Microsoft YaHei UI', 9), bg=self.colors['bg_card'], fg=self.colors['text_secondary']).pack(side=tk.LEFT, padx=(0, 5))
        self.loop_interval_var = tk.StringVar(value="1000")
        loop_interval_entry = tk.Entry(
            loop_frame,
            textvariable=self.loop_interval_var,
            font=('Microsoft YaHei UI', 9),
            width=8,
            bg='white',
            fg=self.colors['text_primary'],
            relief=tk.FLAT,
            borderwidth=1,
            highlightthickness=1,
            highlightbackground=self.colors['border'],
            highlightcolor=self.colors['accent']
        )
        loop_interval_entry.pack(side=tk.LEFT)
        
        # 提示信息
        hint_label = tk.Label(
            control_card,
            text="💡 提示: 若需紧急停止，请快速把鼠标拖到强制停止按钮上并按下",
            font=('Microsoft YaHei UI', 8),
            fg=self.colors['text_muted'],
            bg=self.colors['bg_card']
        )
        hint_label.pack(anchor='w', padx=15, pady=(0, 5))
        
        # 驱动状态显示区域 (仅用于警告)
        status_frame = tk.Frame(control_card, bg=self.colors['bg_card'])
        status_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        # 移除“核心: ...驱动”标签，仅保留下方的未检测警告逻辑
        
        # 如果未加载驱动，显示安装按钮
        if not self.mouse_controller.use_driver:
            install_btn = tk.Button(
                status_frame,
                text="⚠️ 未检测到驱动 - 点击查看安装指引",
                font=('Microsoft YaHei UI', 9),
                bg=self.colors['warning'],
                fg='black',
                relief=tk.FLAT,
                command=self.show_driver_guide
            )
            install_btn.pack(fill=tk.X, pady=(5, 0))
            
            # 自动弹出警告 (延时一下确保主界面加载)
            self.root.after(1000, self.warn_driver_missing)

    def update_stop_key(self, event=None):
        """Deprecated: 停止按键更新 logic removed, simplified to ESC only"""
        pass

    def warn_driver_missing(self):
        messagebox.showwarning(
            "严重警告：驱动未安装",
            "检测到 Interception 驱动未加载！\n\n"
            "这意味着缺少 DLL 文件或驱动服务未运行。\n"
            "强烈建议：关闭程序，直接双击运行 'smart_launcher.py'。\n"
            "它会自动检测及修复环境，并为您启动程序。"
        )
        
    def show_driver_guide(self):
        msg = (
            "推荐启动方式：\n\n"
            "请运行目录下的 'smart_launcher.py'！\n"
            "它拥有智能环境检测功能：\n"
            "1. 自动补充缺失的 DLL 文件\n"
            "2. 自动检测驱动服务状态\n"
            "3. 只在必要时引导安装\n\n"
            "这是解决一切驱动问题的最快方法。"
        )
        messagebox.showinfo("驱动安装指引", msg)

    def create_steps_list(self, parent):
        """创建步骤列表区域"""
        steps_card = tk.Frame(parent, bg=self.colors['bg_card'], relief=tk.FLAT)
        steps_card.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 标题
        title_label = tk.Label(
            steps_card,
            text="步骤列表",
            font=('Microsoft YaHei UI', 13, 'bold'),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_card']
        )
        title_label.pack(anchor='w', padx=15, pady=(15, 10))
        
        # 滚动容器
        canvas_frame = tk.Frame(steps_card, bg=self.colors['bg_card'])
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # 创建Canvas和Scrollbar
        canvas = tk.Canvas(canvas_frame, bg='#FAFAFA', highlightthickness=0)
        scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        self.steps_scrollable_frame = tk.Frame(canvas, bg='#FAFAFA')
        
        self.steps_scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.steps_scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # 滚轮事件现在由全局 _on_mousewheel 方法统一处理
        # 不再使用 bind_all 避免冲突
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.steps_canvas = canvas
        
        # 步骤计数
        self.steps_count_label = tk.Label(
            steps_card,
            text="已添加步骤 0",
            font=('Microsoft YaHei UI', 9),
            fg=self.colors['text_muted'],
            bg=self.colors['bg_card']
        )
        self.steps_count_label.pack(anchor='w', padx=15, pady=(0, 15))
        
    def create_scheme_management(self, parent):
        """创建方案管理区域"""
        scheme_card = tk.Frame(parent, bg=self.colors['bg_card'], relief=tk.FLAT)
        scheme_card.pack(fill=tk.X, pady=(0, 10))
        
        # 标题
        title_label = tk.Label(
            scheme_card,
            text="方案管理",
            font=('Microsoft YaHei UI', 13, 'bold'),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_card']
        )
        title_label.pack(anchor='w', padx=15, pady=(15, 10))
        
        # 按钮区域
        btn_frame = tk.Frame(scheme_card, bg=self.colors['bg_card'])
        btn_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        save_btn = AnimatedButton(
            btn_frame,
            text="💾 保存方案",
            font=('Microsoft YaHei UI', 10),
            fg='white',
            bg=self.colors['accent'],
            hover_bg=self.colors['accent_hover'],
            active_bg=self.colors['accent_active'],
            command=self.save_scheme
        )
        save_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        load_btn = AnimatedButton(
            btn_frame,
            text="📂 加载方案",
            font=('Microsoft YaHei UI', 10),
            fg='white',
            bg=self.colors['accent'],
            hover_bg=self.colors['accent_hover'],
            active_bg=self.colors['accent_active'],
            command=self.load_scheme
        )
        load_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        import_btn = AnimatedButton(
            btn_frame,
            text="📥 导入方案",
            font=('Microsoft YaHei UI', 10),
            fg='white',
            bg='#2196F3',
            hover_bg='#42A5F5',
            active_bg='#1976D2',
            command=self.import_scheme
        )
        import_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        export_btn = AnimatedButton(
            btn_frame,
            text="📤 导出方案",
            font=('Microsoft YaHei UI', 10),
            fg='white',
            bg='#2196F3',
            hover_bg='#42A5F5',
            active_bg='#1976D2',
            command=self.export_scheme
        )
        export_btn.pack(side=tk.LEFT)
        
        # 方案列表
        list_frame = tk.Frame(scheme_card, bg=self.colors['bg_card'])
        list_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        self.scheme_listbox = tk.Listbox(
            list_frame,
            font=('Microsoft YaHei UI', 10),
            bg='#FAFAFA',
            fg=self.colors['text_primary'],
            selectbackground=self.colors['accent'],
            selectforeground='white',
            relief=tk.FLAT,
            borderwidth=1,
            highlightthickness=0,
            height=4
        )
        self.scheme_listbox.pack(fill=tk.BOTH, expand=True)
        self.scheme_listbox.bind('<Double-Button-1>', lambda e: self.load_scheme())
    

        
    def start_record_position(self):
        """开始记录位置模式"""
        self.recording_position = True
        self.record_with_ctrl = False
        self.status_label.config(text="● 记录模式 - 移动鼠标到目标位置后按空格", fg=self.colors['warning'])
    
    def record_current_position(self):
        """记录当前鼠标位置并自动点击"""
        if not self.recording_position:
            return
            
        from pynput.mouse import Controller
        mouse_ctrl = Controller()
        x, y = mouse_ctrl.position
        
        # 自动点击
        key = 'ctrl' if self.record_with_ctrl else None
        self.mouse_controller.click_position(x, y, key)
        
        # 添加步骤
        step_data = {
            'position': (x, y),
            'key': key,
            'delay': 1000,
            'enabled': True
        }
        self.add_step_data(step_data)
        
        self.recording_position = False
        self.status_label.config(text="● 就绪", fg=self.colors['success'])
    
    def on_space_press(self, event):
        """空格键按下事件"""
        if self.recording_position:
            self.record_current_position()
    
    def add_new_step(self):
        """添加新步骤"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        center_x = screen_width // 2
        center_y = screen_height // 2
        
        step_data = {
            'position': (center_x, center_y),
            'key': None,
            'delay': 1000,
            'enabled': True
        }
        self.add_step_data(step_data)
    
    def add_step_data(self, step_data):
        """添加步骤数据并创建UI"""
        self.current_steps.append(step_data)
        self.marker_positions.append(step_data['position'])
        
        # 创建步骤项UI
        step_item = StepItem(
            self.steps_scrollable_frame,
            len(self.current_steps) - 1,
            step_data,
            self.on_step_update,
            self.on_step_delete
        )
        self.step_items.append(step_item)
        
        # 创建浮动标记
        marker_id = len(self.marker_positions)
        marker = FloatingMarker(
            self.root,
            step_data['position'][0],
            step_data['position'][1],
            marker_id,
            on_drag_callback=self.on_marker_drag
        )
        self.floating_markers[marker_id] = marker
        
        self.update_steps_count()
        self.steps_canvas.update_idletasks()
        self.steps_canvas.configure(scrollregion=self.steps_canvas.bbox("all"))
    
    def on_step_update(self, step_index, field, value):
        """步骤更新回调"""
        if step_index < len(self.current_steps):
            self.current_steps[step_index][field] = value
            if field == 'position' and step_index < len(self.marker_positions):
                self.marker_positions[step_index] = value
    
    def on_step_delete(self, step_index):
        """删除步骤"""
        if self.is_running:
            messagebox.showwarning("警告", "执行中无法删除步骤！")
            return
        
        # 销毁对应的浮动标记
        marker_id = step_index + 1
        if marker_id in self.floating_markers:
            self.floating_markers[marker_id].destroy()
            del self.floating_markers[marker_id]
        
        # 删除数据
        if step_index < len(self.current_steps):
            self.current_steps.pop(step_index)
        if step_index < len(self.marker_positions):
            self.marker_positions.pop(step_index)
        
        # 重新创建UI
        self.refresh_steps_ui()
    
    def on_create_marker(self, step_index):
        """创建标记"""
        if step_index < len(self.current_steps):
            step_data = self.current_steps[step_index]
            position = step_data['position']
            
            marker_id = step_index + 1
            if marker_id not in self.floating_markers:
                marker = FloatingMarker(
                    self.root,
                    position[0],
                    position[1],
                    marker_id,
                    on_drag_callback=self.on_marker_drag
                )
                self.floating_markers[marker_id] = marker
    
    def on_marker_drag(self, marker_id, x, y):
        """标记拖动回调"""
        step_index = marker_id - 1
        if step_index < len(self.current_steps):
            self.current_steps[step_index]['position'] = (x, y)
            if step_index < len(self.marker_positions):
                self.marker_positions[step_index] = (x, y)
    
    def refresh_steps_ui(self):
        """刷新步骤UI"""
        # 清除所有步骤项 (必须彻底销毁widget)
        for widget in self.steps_scrollable_frame.winfo_children():
            widget.destroy()
        
        self.step_items.clear()
        
        # 重新创建
        for idx, step_data in enumerate(self.current_steps):
            step_item = StepItem(
                self.steps_scrollable_frame,
                idx,
                step_data,
                self.on_step_update,
                self.on_step_delete
            )
            self.step_items.append(step_item)
        
        # 重新创建标记
        for marker in self.floating_markers.values():
            marker.destroy()
        self.floating_markers.clear()
        
        for idx, step_data in enumerate(self.current_steps):
            marker_id = idx + 1
            position = step_data['position']
            marker = FloatingMarker(
                self.root,
                position[0],
                position[1],
                marker_id,
                on_drag_callback=self.on_marker_drag
            )
            self.floating_markers[marker_id] = marker
        
        self.update_steps_count()
        self.steps_canvas.update_idletasks()
        self.steps_canvas.configure(scrollregion=self.steps_canvas.bbox("all"))
    
    def update_steps_count(self):
        """更新步骤计数"""
        count = len(self.current_steps)
        self.steps_count_label.config(text=f"已添加步骤 {count}")
    
    def start_execution(self):
        """开始执行"""
        if not self.current_steps:
            messagebox.showwarning("警告", "请先添加至少一个步骤！")
            return
        
        enabled_steps = [s for s in self.current_steps if s.get('enabled', True)]
        if not enabled_steps:
            messagebox.showwarning("警告", "至少需要启用一个步骤！")
            return
        
        try:
            self.current_loop_count = int(self.loop_count_var.get())
            self.current_loop_interval = int(self.loop_interval_var.get())
            if self.current_loop_count <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("错误", "循环次数和间隔必须是大于0的整数！")
            return
        
        self.loop_enabled = self.loop_var.get()
        self.is_running = True
        self.is_paused = False
        self.stop_flag = False
        
        # 隐藏所有浮动标记
        for marker in self.floating_markers.values():
            marker.window.withdraw()
        
        self.execute_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.current_stop_key = 'esc' # 强制使用ESC
        self.status_label.config(text=f"● 正在运行中，按 ESC 键停止", fg=self.colors['success'])
        
        # 设置停止按键监听
        self.mouse_controller.setup_hotkey('esc', self.force_stop)
        
        # 在新线程中执行
        self.execution_thread = threading.Thread(target=self.execute_steps, daemon=True)
        self.execution_thread.start()
    
    def smart_sleep(self, seconds):
        """智能等待，支持被停止信号中断"""
        if seconds <= 0:
            return
            
        end_time = time.time() + seconds
        while time.time() < end_time:
            if self.stop_flag:
                return
            # 每次只睡很短时间，保证响应
            sleep_time = min(0.1, end_time - time.time())
            if sleep_time > 0:
                time.sleep(sleep_time)
    
    def force_stop(self):
        """强制停止"""
        self.stop_flag = True
        self.is_paused = False
        print("Stop signal received")
    
    def execute_steps(self):
        """执行步骤"""
        try:
            # 启动后先等待1秒
            self.smart_sleep(1.0)
            
            # 确定循环逻辑
            target_loops = self.current_loop_count if self.loop_enabled else 1
            completed_loops = 0
            
            while not self.stop_flag and completed_loops < target_loops:
                
                enabled_steps = [s for s in self.current_steps if s.get('enabled', True)]
                
                for step in enabled_steps:
                    if self.stop_flag:
                        break
                    
                    # 使用智能等待替代普通sleep，支持随时中断
                    while self.is_paused and not self.stop_flag:
                        self.smart_sleep(0.1)
                    
                    if self.stop_flag:
                        break
                    
                    position = step['position']
                    key = step.get('key')
                    delay = step.get('delay', 1000)
                    
                    self.mouse_controller.click_position(position[0], position[1], key)
                    self.smart_sleep(delay / 1000.0)
                
                if self.stop_flag:
                    break
                    
                completed_loops += 1
                
                # 如果还有下一次循环，执行循环间隔
                if completed_loops < target_loops:
                    self.smart_sleep(self.current_loop_interval / 1000.0)
                
        except Exception as exc:
            error_msg = str(exc)
            self.root.after(0, lambda msg=error_msg: messagebox.showerror("错误", f"执行出错: {msg}"))
        finally:
            self.root.after(0, self.execution_finished)
    
    def execution_finished(self):
        """执行完成"""
        self.is_running = False
        self.is_paused = False
        self.execute_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_label.config(text="● 就绪", fg=self.colors['success'])
        
        # 清理热键监听
        self.mouse_controller.cleanup_hotkey()
        
        # 重新显示所有浮动标记
        for marker in self.floating_markers.values():
            marker.window.deiconify()
    
    def save_scheme(self):
        """保存方案"""
        if not self.current_steps:
            messagebox.showwarning("警告", "没有可保存的方案！")
            return
        
        scheme_name = simpledialog.askstring("保存方案", "请输入方案名称:")
        if not scheme_name:
            return
        
        scheme_data = {
            'name': scheme_name,
            'steps': self.current_steps,
            'loop_count': int(self.loop_count_var.get()) if self.loop_count_var.get() else 1,
            'loop_interval': int(self.loop_interval_var.get()) if self.loop_interval_var.get() else 1000,
            'loop_enabled': self.loop_enabled,
            'stop_key': self.current_stop_key
        }
        
        if self.config_manager.save_scheme(scheme_name, scheme_data):
            messagebox.showinfo("成功", f"方案 '{scheme_name}' 已保存！")
            self.load_saved_schemes()
        else:
            messagebox.showerror("错误", "保存方案失败！")
    
    def load_scheme(self):
        """加载方案"""
        if self.is_running:
            messagebox.showwarning("警告", "执行中无法加载方案！")
            return
        
        selection = self.scheme_listbox.curselection()
        if not selection:
            messagebox.showinfo("提示", "请先选择要加载的方案")
            return
        
        scheme_name = self.scheme_listbox.get(selection[0])
        scheme_data = self.config_manager.load_scheme(scheme_name)
        
        if scheme_data:
            # 清除现有数据
            for marker in self.floating_markers.values():
                marker.destroy()
            self.floating_markers.clear()
            self.current_steps.clear()
            self.marker_positions.clear()
            
            # 加载步骤 (只加载数据，不直接用于循环中创建UI)
            # 必须先全部清理干净再加载，避免UI列表无限叠加
            
            loaded_steps = scheme_data.get('steps', [])
            self.current_steps = loaded_steps
            # 重新构建marker_positions以保持同步
            self.marker_positions = [s['position'] for s in self.current_steps]

            # 加载设置
            self.loop_count_var.set(str(scheme_data.get('loop_count', 1)))
            self.loop_interval_var.set(str(scheme_data.get('loop_interval', 1000)))
            self.loop_var.set(scheme_data.get('loop_enabled', False))
            self.loop_enabled = scheme_data.get('loop_enabled', False)
            
            # 刷新UI界面
            self.refresh_steps_ui()
            
            messagebox.showinfo("成功", f"方案 '{scheme_name}' 已加载！")
        else:
            messagebox.showerror("错误", "加载方案失败！")
    
    def import_scheme(self):
        """导入方案（从文件选择）"""
        if self.is_running:
            messagebox.showwarning("警告", "执行中无法导入方案！")
            return
        
        file_path = filedialog.askopenfilename(
            title="选择要导入的方案文件",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                scheme_data = json.load(f)
            
            # 清除现有数据
            for marker in self.floating_markers.values():
                marker.destroy()
            self.floating_markers.clear()
            self.current_steps.clear()
            self.marker_positions.clear()
            
            # 加载步骤
            loaded_steps = scheme_data.get('steps', [])
            self.current_steps = loaded_steps
            self.marker_positions = [s['position'] for s in self.current_steps]
            
            # 加载设置
            self.loop_count_var.set(str(scheme_data.get('loop_count', 1)))
            self.loop_interval_var.set(str(scheme_data.get('loop_interval', 1000)))
            self.loop_var.set(scheme_data.get('loop_enabled', False))
            self.loop_enabled = scheme_data.get('loop_enabled', False)
            
            # 刷新UI界面
            self.refresh_steps_ui()
            
            # 保存到本地schemes文件夹
            scheme_name = scheme_data.get('name', '导入的方案')
            self.config_manager.save_scheme(scheme_name, scheme_data)
            
            messagebox.showinfo("成功", f"方案 '{scheme_name}' 已导入并保存！")
            self.load_saved_schemes()
        except Exception as e:
            messagebox.showerror("错误", f"导入方案失败: {str(e)}")
    
    def export_scheme(self):
        """导出方案（保存到指定位置）"""
        if not self.current_steps:
            messagebox.showwarning("警告", "没有可导出的方案！")
            return
        
        scheme_name = simpledialog.askstring("导出方案", "请输入方案名称:")
        if not scheme_name:
            return
        
        file_path = filedialog.asksaveasfilename(
            title="保存方案文件",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")],
            initialfile=f"{scheme_name}.json"
        )
        
        if not file_path:
            return
        
        scheme_data = {
            'name': scheme_name,
            'steps': self.current_steps,
            'loop_count': int(self.loop_count_var.get()) if self.loop_count_var.get() else 1,
            'loop_interval': int(self.loop_interval_var.get()) if self.loop_interval_var.get() else 1000,
            'loop_enabled': self.loop_enabled,
            'stop_key': self.current_stop_key
        }
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(scheme_data, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("成功", f"方案已导出到: {file_path}")
        except Exception as e:
            messagebox.showerror("错误", f"导出方案失败: {str(e)}")
    
    def load_saved_schemes(self):
        """加载已保存的方案列表"""
        self.scheme_listbox.delete(0, tk.END)
        schemes = self.config_manager.list_schemes()
        for scheme in schemes:
            self.scheme_listbox.insert(tk.END, scheme)
    

    
    def setup_icon(self):
        """设置窗口图标"""
        if not PIL_AVAILABLE:
            return
        
        # 查找icon文件夹中的图片
        icon_files = []
        if self.icon_folder.exists():
            for ext in ['*.png', '*.jpg', '*.jpeg', '*.ico', '*.bmp']:
                icon_files.extend(self.icon_folder.glob(ext))
                icon_files.extend(self.icon_folder.glob(ext.upper()))
        
        if icon_files:
            try:
                icon_path = icon_files[0]
                img = Image.open(icon_path)
                
                # 使用 iconphoto 设置图标 (支持更高质量和尺寸)
                # 这种方式在任务栏和标题栏显示的图标通常更清晰、更大
                photo = ImageTk.PhotoImage(img)
                self.root.iconphoto(True, photo)
                
            except Exception as e:
                print(f"加载图标失败: {e}")
    
    def run(self):
        """运行主循环"""
        self.root.mainloop()
