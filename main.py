"""
明日方舟：终末地 - 物资转移助手
主程序入口
"""

import sys
import os
import ctypes
from gui import MainWindow

def is_admin():
    """检查是否以管理员权限运行"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False

def run_gui():
    """GUI 启动入口"""
    # Windows DPI 感知：让 Tk 字体/控件更清晰（避免“糊”）
    try:
        # Win 8.1+ per-monitor DPI aware
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            # Win7/8 system DPI aware
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

    # 确保程序可以找到资源文件
    if getattr(sys, 'frozen', False):
        # 如果是打包后的exe
        application_path = sys._MEIPASS
    else:
        # 如果是开发模式
        application_path = os.path.dirname(os.path.abspath(__file__))
    
    print("Starting application...")
    print(f"Running in: {application_path}")
    
    # 检查管理员权限
    if not is_admin():
        print("")
        print("=" * 60)
        print("（可忽略）警告: 程序未以管理员权限运行！")
        print("在游戏中可能无法正常进行鼠标点击操作。")
        print("建议: 右键点击程序 -> 以管理员身份运行")
        print("=" * 60)
        print("")
    else:
        print("程序以管理员权限运行")
    
    try:
        app = MainWindow()
        print("GUI initialized, entering main loop...")
        app.run()
    except ImportError as e:
        print("Error: Required modules not found.")
        print(f"Details: {e}")
        print("Please ensure you have installed requirements:")
        print("pip install -r requirements.txt")
        input("Press Enter to exit...")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")

if __name__ == "__main__":
    run_gui()
