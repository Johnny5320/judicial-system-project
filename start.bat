@echo off
chcp 65001 >nul 2>&1
title 安置帮教智能台账系统

echo ============================================
echo   安置帮教智能台账系统 - 一键启动
echo ============================================
echo.

cd /d "%~dp0judicial-system\backend"

REM ========== 查找 Python ==========
set "PYTHON_CMD="

REM 优先检查 py launcher (Windows 官方安装器自带)
py -3 --version >nul 2>&1
if %errorlevel% equ 0 (
    set "PYTHON_CMD=py -3"
    goto :found_python
)

REM 检查 PATH 中的 python
python --version >nul 2>&1
if %errorlevel% equ 0 (
    REM 确认不是其他软件的 python（检查路径）
    for /f "delims=" %%i in ('where python 2^>nul') do (
        echo %%i | findstr /i "inkscape\|gimp\|blender\|nvidia" >nul
        if errorlevel 1 (
            set "PYTHON_CMD=python"
            goto :found_python
        )
    )
    REM 如果所有 python 都在特殊路径中，还是用第一个
    set "PYTHON_CMD=python"
    goto :found_python
)

REM 检查常见安装路径
for %%P in (
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
    "C:\Python312\python.exe"
    "C:\Python311\python.exe"
    "C:\Python310\python.exe"
) do (
    if exist %%P (
        set "PYTHON_CMD=%%P"
        goto :found_python
    )
)

echo [错误] 未找到 Python，请先安装 Python 3.10+
echo 下载地址: https://www.python.org/downloads/
echo 安装时请勾选 "Add Python to PATH"
pause
exit /b 1

:found_python
echo 找到 Python: %PYTHON_CMD%
%PYTHON_CMD% --version
echo.

REM ========== 创建虚拟环境 ==========
if not exist ".venv\Scripts\python.exe" (
    echo [1/3] 首次运行，正在创建虚拟环境...
    %PYTHON_CMD% -m venv .venv
    if %errorlevel% neq 0 (
        echo [错误] 创建虚拟环境失败
        pause
        exit /b 1
    )
    echo 虚拟环境创建完成
    echo.
)

REM 使用虚拟环境的 python（不依赖 activate）
set "VENV_PYTHON=.venv\Scripts\python.exe"
set "VENV_PIP=.venv\Scripts\pip.exe"

REM ========== 安装依赖 ==========
if not exist ".venv\.deps_installed" (
    echo [2/3] 正在安装依赖（首次需要几分钟，请耐心等待）...
    %VENV_PIP% install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt -q
    if %errorlevel% neq 0 (
        echo [错误] 安装依赖失败，请检查网络连接
        pause
        exit /b 1
    )
    echo. > .venv\.deps_installed
    echo 依赖安装完成
    echo.
)

REM ========== 创建配置文件 ==========
if not exist ".env" (
    copy .env.example .env >nul
    echo 已创建默认配置文件 .env
)

REM ========== 启动服务 ==========
echo [3/3] 启动服务...
echo.
echo ============================================
echo   系统已启动！
echo.
echo   本机访问: http://localhost:8000
echo   默认账号: admin / admin123
echo.
echo   首次登录请修改默认密码
echo   按 Ctrl+C 可停止服务
echo   关闭此窗口也会停止服务
echo ============================================
echo.

%VENV_PYTHON% -m uvicorn app.main:app --host 0.0.0.0 --port 8000

pause
