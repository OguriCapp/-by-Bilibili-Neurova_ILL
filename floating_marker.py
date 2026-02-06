"""
浮动标记窗口
在屏幕上显示可拖动的三角形标记
"""

import tkinter as tk
from tkinter import Canvas

class FloatingMarker:
    def __init__(self, parent, x, y, marker_id, on_drag_callback=None):
        self.parent = parent
        self.marker_id = marker_id
        self.on_drag_callback = on_drag_callback
        self._last_pos = (x, y)  # 初始化坐标
        
        # 创建浮动窗口
        self.window = tk.Toplevel(parent)
        self.window.overrideredirect(True)  # 无边框
        self.window.attributes('-topmost', True)  # 置顶
        self.window.attributes('-alpha', 0.9)  # 半透明
        
        # 设置窗口大小
        self.window.geometry("60x80")
        
        # 移动到指定位置（三角形顶点位置）
        self.window.geometry(f"+{x-30}+{y-10}")
        
        # 创建Canvas
        self.canvas = Canvas(
            self.window,
            width=60,
            height=80,
            bg='white',
            highlightthickness=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # 绘制倒立三角形
        self.draw_triangle()
        
        # 绑定拖动事件
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        
        self.dragging = False
        self.drag_start_x = 0
        self.drag_start_y = 0
        
    def draw_triangle(self):
        """绘制倒立三角形和序号"""
        self.canvas.delete("all")
        
        # 三角形参数
        center_x = 30
        top_y = 10
        triangle_size = 15
        
        # 绘制倒立三角形
        points = [
            center_x, top_y,  # 顶点
            center_x - triangle_size, top_y + triangle_size * 2,  # 左下
            center_x + triangle_size, top_y + triangle_size * 2   # 右下
        ]
        
        # 填充三角形（B站粉色）
        self.canvas.create_polygon(
            points,
            fill='#FB7299',
            outline='#FF6699',
            width=2
        )
        
        # 绘制序号
        self.canvas.create_text(
            center_x, top_y + triangle_size * 2 + 15,
            text=str(self.marker_id),
            font=('Microsoft YaHei UI', 12, 'bold'),
            fill='#333333'
        )
        
        # 绘制坐标（小字）- 实时更新
        if hasattr(self, '_last_pos'):
            self.canvas.create_text(
                center_x, top_y + triangle_size * 2 + 30,
                text=f"({self._last_pos[0]}, {self._last_pos[1]})",
                font=('Microsoft YaHei UI', 7),
                fill='#999999'
            )
    
    def on_click(self, event):
        """点击事件"""
        self.dragging = True
        self.drag_start_x = event.x
        self.drag_start_y = event.y
    
    def on_drag(self, event):
        """拖动事件"""
        if self.dragging:
            # 计算新位置
            new_x = self.window.winfo_x() + event.x - self.drag_start_x
            new_y = self.window.winfo_y() + event.y - self.drag_start_y
            
            # 移动窗口
            self.window.geometry(f"+{new_x}+{new_y}")
            
            # 计算屏幕坐标
            screen_x = self.window.winfo_rootx() + 30
            screen_y = self.window.winfo_rooty() + 10
            self._last_pos = (screen_x, screen_y)
            
            # 更新坐标显示
            self.draw_triangle()
            
            # 回调通知父窗口
            if self.on_drag_callback:
                self.on_drag_callback(self.marker_id, screen_x, screen_y)
    
    def on_release(self, event):
        """释放事件"""
        if self.dragging:
            self.dragging = False
            if self.on_drag_callback:
                screen_x = self.window.winfo_rootx() + 30
                screen_y = self.window.winfo_rooty() + 10
                self.on_drag_callback(self.marker_id, screen_x, screen_y)
    
    def get_position(self):
        """获取标记位置（三角形顶点）"""
        screen_x = self.window.winfo_rootx() + 30
        screen_y = self.window.winfo_rooty() + 10
        return (screen_x, screen_y)
    
    def destroy(self):
        """销毁窗口"""
        self.window.destroy()
