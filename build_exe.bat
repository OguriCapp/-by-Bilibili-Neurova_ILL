@echo off
chcp 65001
cls
echo ==========================================
echo       终末地物资转移助手 - 自动打包脚本
echo ==========================================
echo.

:: 1. 检查 Python 环境
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到 Python，请先安装 Python！
    pause
    exit /b
)

:: 2. 安装打包工具和依赖
echo [1/3] Install dependencies...
python -m pip install pyinstaller pillow pynput --disable-pip-version-check

:: 3. 清理旧文件
echo [2/3] Clean old files...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist "终末地物资转移助手.spec" del "终末地物资转移助手.spec"

:: 4. 执行打包
echo [3/3] Start packaging...

:: Minimal Build Script
:: Only compiles smart_launcher.py into an EXE.
:: No bundling of dependencies/resources.
:: The resulting EXE expects to find files (dll, installer, icon) in its own folder.

python -m PyInstaller -F ^
    --name "终末地物资转移助手" ^
    --icon "icon/temp_icon.ico" ^
    --hidden-import "PIL" ^
    --hidden-import "PIL.ImageTk" ^
    --hidden-import "tkinter" ^
    smart_launcher.py

if %errorlevel% neq 0 (
    echo.
    echo [Failure] Packaging failed.
    pause
    exit /b
)

echo.
echo ==========================================
echo              SUCCESS!
echo ==========================================
echo EXE created in: dist\终末地物资转移助手.exe
echo.
echo NOTE: moving this EXE to your source folder to run it.
echo.
pause

echo.
echo ==========================================
echo              ✅ 打包成功！
echo ==========================================
echo 可执行文件位于: dist\终末地物资转移助手.exe
echo.
echo 您可以将该 exe 文件直接发送给用户。
echo 用户无需安装 Python，开箱即用。
echo.
pause
