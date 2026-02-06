# 终末地跨区域物资转移助手 (Endfield Auto Transport)

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)
![Status](https://img.shields.io/badge/status-Stable-brightgreen.svg)

## 📌 项目简介

这是一个专为《明日方舟：终末地》设计的轻量级、非侵入式物资转移辅助工具。它通过 **Interception 驱动** 进行硬件级鼠标/键盘模拟，旨在帮助玩家解放双手，完成繁琐的跨区域运输任务。

**作者**: B站-Neurova_ILL

> **⚠️ 核心特性**：
> - **硬件级模拟**：基于 Interception 驱动，输入信号与物理设备完全一致，极大降低检测风险。
> - **智能启动**：全自动环境自检，缺失驱动自动引导安装。
> - **方案管理**：支持保存多种运输路线方案，方便分享与导入。
> - **非外挂**：不读取内存，不篡改游戏数据，仅做纯粹的图像/坐标模拟。

---

## 🚀 快速开始 (用户篇)

1. **下载**: 从 Releases 页面下载最新的 `终末地物资转移助手.exe`。
2. **运行**: 双击运行程序。
   - **首次运行**：程序会自动检测环境。如果缺少驱动，会弹出安装向导，请点击“立即安装”并在完成后**重启电脑**。
3. **设置**:
   - 记录坐标：点击按钮，按步骤录制鼠标点击位置。
   - 添加步骤：按需添加点击或按键操作（支持 Ctrl 组合键）。
   - 保存方案：给你的路线起个名字保存下来。
4. **启动**: 点击“执行所有步骤”，助手将自动接管操作。
   - **紧急停止**：随时按下设定的停止键（默认 F9）即可中断。

---

## 💻 开发指南 (开发者篇)

欢迎有兴趣的朋友参与维护和升级！

### 环境准备
```bash
# 克隆仓库
git clone https://github.com/YourRepo/EndfieldAutoTransport.git
cd EndfieldAutoTransport

# 安装依赖
pip install -r requirements.txt
```

### 核心文件说明
- `smart_launcher.py`: 程序的入口，负责驱动检测和引导。
- `gui.py`: Tkinter 构建的图形界面。
- `mouse_controller.py`: 核心控制逻辑，封装了驱动调用。
- `interception_wrapper.py`: Python 对 Interception DLL 的 ctypes 封装。

### 打包发布
运行项目根目录下的 `build_exe.bat` 即可生成单文件 EXE。

---

## ❓ 常见问题 (FAQ)

**Q: 为什么需要重启电脑？**
A: 该软件依赖底层的 Interception 驱动来模拟真实的鼠标点击。驱动安装后必须由 Windows 内核加载，重启是必要步骤。

**Q: 会封号吗？**
A: 本软件仅模拟物理硬件信号，不读取内存也不修改游戏文件，理论上安全性极高。但任何辅助工具都有风险，请适度使用。

**Q: 方案文件在哪里？**
A: 在 EXE 同级目录下的 `schemes` 文件夹中。如果没有，运行一次程序后会自动创建。

---

## ⚖️ 免责声明 (Disclaimer)

**请仔细阅读以下条款，下载或使用本软件即视为您同意以下内容：**

1.  **仅供学习交流**：本软件主要用于编程学习和技术交流，旨在探索 Python 在自动化控制领域的应用。
2.  **非商业用途**：本软件完全免费开源，严禁用于任何商业目的或非法牟利。
3.  **风险自担**：
    - 开发者不对因使用本软件导致的任何账号封禁、数据丢失、硬件损坏或其他损失承担责任。
    - 请勿在竞技性强或明令禁止宏辅助的场景下使用。
4.  **无恶意行为**：本软件不包含任何恶意代码、病毒或后门。Interception 驱动为公开合法的第三方驱动。
5.  **最终解释权**：在法律允许范围内，作者保留对本软件的最终解释权。

---

**Enjoy the game! 🎉**
