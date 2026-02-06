"""
终末地物资转移助手 - 智能启动器
功能：
1. 自动检测 Interception 驱动环境
2. 如果缺失，提供图形化引导安装
3. 驱动就绪后，自动启动主程序
"""

import os
import sys
import ctypes
import subprocess
import tkinter as tk
from tkinter import messagebox

# 尝试导入主程序入口
try:
    import main as main_app
except ImportError:
    main_app = None

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

class LauncherApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw() # 默认隐藏主窗口
        
        # 确定基础路径
        if getattr(sys, 'frozen', False):
            self.base_path = os.path.dirname(sys.executable)
        else:
            self.base_path = os.path.dirname(os.path.abspath(__file__))

    def check_and_launch(self):
        """检查环境并决定流程"""
        status, debug_code = self.check_environment()
        
        if status:
            # 环境正常，启动主程序
            self.launch_main_app()
        else:
            # 环境异常，显示引导窗口
            self.show_install_guide(debug_code)

    def check_environment(self):
        """检查驱动环境，返回 (Bool, Code)"""
        # DLL 路径
        dll_name = "interception.dll"
        dll_path = os.path.join(self.base_path, dll_name)
        
        if not os.path.exists(dll_path):
            return False, "DLL_MISSING"

        try:
            # Python 3.8+ DLL 路径处理
            if hasattr(os, 'add_dll_directory'):
                try:
                    os.add_dll_directory(self.base_path)
                except:
                    pass
            
            # 尝试加载
            try:
                _dll = ctypes.cdll.LoadLibrary(dll_path)
            except OSError:
                # 可能是缺失依赖 (如 VC++ Runtime)
                return False, "DLL_LOAD_FAIL"
            
            # 设置函数签名
            try:
                _dll.interception_create_context.restype = ctypes.c_void_p
                _dll.interception_destroy_context.argtypes = [ctypes.c_void_p]
                
                # 尝试创建 Context
                context = _dll.interception_create_context()
                if context:
                    _dll.interception_destroy_context(context)
                    return True, "READY"
                else:
                    # Context 创建失败，通常是因为 Service 没启动（没装驱动或没重启）
                    return False, "SERVICE_NOT_RUNNING"
            except Exception:
                 return False, "FUNC_CALL_FAIL"
                
        except Exception:
            return False, "UNKNOWN_ERROR"

    def show_install_guide(self, debug_code):
        """显示图形化安装引导 (UI 优化版)"""
        self.root.deiconify() # 显示窗口
        self.root.title("首次运行配置")
        self.root.geometry("480x320")
        self.root.resizable(False, False)
        
        # 居中
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - 480) // 2
        y = (screen_height - 320) // 2
        self.root.geometry(f"+{x}+{y}")
        
        # UI 内容
        frame = tk.Frame(self.root, padx=25, pady=25, bg="white")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        tk.Label(frame, text="初始化硬件模拟驱动", font=("Microsoft YaHei UI", 16, "bold"), fg="#333", bg="white").pack(anchor="w", pady=(0, 15))
        
        # 状态分析文案
        if debug_code == "SERVICE_NOT_RUNNING":
            status_text = "核心服务未运行，通常是因为驱动尚未安装或安装后未重启。"
        elif debug_code == "DLL_MISSING":
            status_text = "核心组件缺失 (interception.dll)。请重新解压软件。"
        else:
            status_text = f"驱动环境检测异常 (代码: {debug_code})。"

        # 说明文字
        msg_text = (
            f"{status_text}\n\n"
            "本程序需要 Interception 驱动来模拟真实的鼠标点击，\n"
            "从而避开游戏的安全屏蔽。\n\n"
            "✅ 一次性安装，永久有效\n"
            "✅ 安全无毒，不影响系统性能\n"
        )
        
        tk.Label(frame, text=msg_text, font=("Microsoft YaHei UI", 10), justify=tk.LEFT, fg="#555", bg="white").pack(anchor="w", pady=(0, 15))
        
        # 按钮区
        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.pack(fill=tk.X, pady=10)
        
        install_btn = tk.Button(
            btn_frame, 
            text="一键安装驱动 (需重启)", 
            font=("Microsoft YaHei UI", 10, "bold"), 
            bg="#007ACC", 
            fg="white",
            relief=tk.FLAT,
            padx=20, 
            pady=8,
            cursor="hand2",
            command=self.install_driver
        )
        install_btn.pack(side=tk.LEFT)
        
        exit_btn = tk.Button(
            btn_frame, 
            text="退出程序", 
            font=("Microsoft YaHei UI", 10), 
            bg="#f0f0f0", 
            fg="#333",
            relief=tk.FLAT,
            padx=15, 
            pady=8,
            cursor="hand2",
            command=self.root.quit
        )
        exit_btn.pack(side=tk.RIGHT)
        
        # 底部额外信息
        if debug_code != "SERVICE_NOT_RUNNING":
             tk.Label(frame, text="如反复出现此窗口，请查看目录下 diagnosis_log.txt", font=("Microsoft YaHei UI", 8), fg="#999", bg="white").pack(side=tk.BOTTOM, anchor="w")

        self.root.mainloop()

    def install_driver(self):
        """执行安装逻辑"""
        installer_name = "install-interception.exe"
        installer_src = os.path.join(self.base_path, installer_name)
        
        if not os.path.exists(installer_src):
            messagebox.showerror("文件缺失", f"找不到安装程序: {installer_src}\n请检查文件是否完整。")
            return

        # 检查管理员权限
        if not is_admin():
            messagebox.showwarning("权限提示", "安装驱动需要管理员权限。\n\n点击确定后，请在弹出的窗口中允许运行。")
            try:
                # 提权运行 installer /install
                ret = ctypes.windll.shell32.ShellExecuteW(
                    None, 
                    "runas", 
                    installer_src, 
                    "/install", 
                    None, 
                    1
                )
                if ret > 32: # Success
                    messagebox.showinfo("操作已执行", "黑窗口关闭后，请【重启电脑】！\n\n重启后再次打开本程序即可直接使用。")
                    self.root.quit()
                else:
                    messagebox.showerror("安装未完成", "无法获取管理员权限，请手动右键以管理员身份运行。")
            except Exception as e:
                messagebox.showerror("错误", f"调用失败: {e}")
            return
            
        # 如果已经是管理员
        try:
            # 隐藏窗口执行
            subprocess.run([installer_src, "/install"], shell=True)
            messagebox.showinfo("安装成功", "✅ 驱动已注册。\n\n请务必【重启电脑】生效！\n重启后再次运行本程序即可。")
            self.root.quit()
        except Exception as e:
            messagebox.showerror("执行错误", f"安装失败: {e}")

    def launch_main_app(self):
        """启动主程序"""
        if main_app:
            self.root.destroy()
            try:
                main_app.run_gui()
            except Exception as e:
                ctypes.windll.user32.MessageBoxW(0, f"程序运行时发生错误:\n{e}", "运行错误", 0x10)
        else:
            messagebox.showerror("错误", "核心模块 (main.py) 丢失，无法启动。")
            self.root.destroy()

if __name__ == "__main__":
    app = LauncherApp()
    app.check_and_launch()
