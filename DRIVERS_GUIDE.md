# Interception 驱动安装指南

为了让鼠标点击在游戏中生效并规避检测，程序支持 Interception 驱动。这是一个系统级的鼠标键盘驱动，需要您手动安装。

## 1. 下载驱动
下载最新版本的 Interception 驱动：
https://github.com/oblitum/Interception/releases/latest

## 2. 安装步骤
1. 解压下载的 `.zip` 文件。
2. 找到 `command line installer` 目录。
3. **以管理员身份**打开命令提示符 (CMD) 或 PowerShell。
   - 在开始菜单搜 "cmd"，右键 "以管理员身份运行"。
4. 在命令行中进入解压后的 `command line installer` 目录。
5. 运行安装命令：
   ```cmd
   install-interception.exe /install
   ```
6. 如果提示成功，**重启电脑**。

## 3. 配置程序
为了让 Python 程序能调用驱动，你需要将 `Interception` 的 DLL 文件放入程序目录：
1. 在解压包中找到 `library/x64` (如果是64位系统) 或 `library/x86` 目录。
2. 复制 `interception.dll` 文件。
3. 将其粘贴到本程序 (`main.py` 所在) 的目录下。

## 4. 验证
重新启动本程序。如果安装成功，界面右上角会显示绿色状态：
> 核心: Interception驱动

如果显示黄色 "Win32 API"，说明 DLL 未找到或驱动未正常加载，程序将使用标准模拟模式。

---
**注意**：无论是否安装驱动，程序都已内置"拟人化防封号"功能（随机延迟+微小抖动），建议始终保持开启。
