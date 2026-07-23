@echo off
chcp 65001 >nul 2>&1
setlocal enabledelayedexpansion

:: ============================================================
::  安置帮教智能台账系统 — 一键启动脚本 (Windows)
::  用法: scripts\start.bat
:: ============================================================

echo.
echo  [INFO] 安置帮教智能台账系统 — 启动脚本
echo.

:: --- 定位项目目录 ---
set "SCRIPT_DIR=%~dp0"
set "BACKEND_DIR=%SCRIPT_DIR%..\judicial-system\backend"

cd /d "%BACKEND_DIR%"
if errorlevel 1 (
    echo  [FAIL] 无法进入后端目录: %BACKEND_DIR%
    exit /b 1
)

:: --- 1. 检查 Python ---
echo  [INFO] 检查 Python 版本 ...
set "PYTHON="

where python3 >nul 2>&1 && set "PYTHON=python3"
if "!PYTHON!"=="" where python >nul 2>&1 && set "PYTHON=python"
if "!PYTHON!"=="" (
    echo  [FAIL] 未找到 Python，请先安装 Python 3.10+
    exit /b 1
)

for /f "tokens=*" %%i in ('!PYTHON! -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"') do set "PY_VER=%%i"
echo  [ OK ] Python !PY_VER!

:: 简单版本检查（只检查主版本号 >= 3）
for /f "tokens=1 delims=." %%a in ("!PY_VER!") do set "PY_MAJOR=%%a"
if !PY_MAJOR! LSS 3 (
    echo  [FAIL] Python 版本过低，需要 ^>= 3.10
    exit /b 1
)

:: --- 2. 创建虚拟环境 ---
set "VENV_DIR=%BACKEND_DIR%\.venv"

if not exist "%VENV_DIR%\Scripts\activate.bat" (
    echo  [INFO] 创建虚拟环境 ...
    !PYTHON! -m venv "%VENV_DIR%"
    echo  [ OK ] 虚拟环境已创建
) else (
    echo  [INFO] 虚拟环境已存在，跳过创建
)

:: 激活
call "%VENV_DIR%\Scripts\activate.bat"
echo  [ OK ] 虚拟环境已激活

:: --- 3. 安装依赖 ---
echo  [INFO] 安装 Python 依赖 ...
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo  [ OK ] 依赖安装完成

:: --- 4. 数据库初始化说明 ---
echo  [INFO] 数据库将在服务启动时自动初始化 (含默认管理员 admin / admin123)

:: --- 5. 启动服务 ---
set "HOST=0.0.0.0"
set "PORT=8000"

echo.
echo  ====================================================
echo    安置帮教智能台账系统 — 启动中 ...
echo  ====================================================
echo.
echo    后端 API:     http://%HOST%:%PORT%
echo    API 文档:     http://%HOST%:%PORT%/docs
echo    前端页面:     用浏览器打开 judicial-system\frontend\index.html
echo    默认账号:     admin / admin123
echo.
echo    按 Ctrl+C 停止服务
echo  ====================================================
echo.

uvicorn app.main:app --host %HOST% --port %PORT% --reload

endlocal
