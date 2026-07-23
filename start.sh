#!/bin/bash
# 安置帮教智能台账系统 — 一键启动脚本 (Linux/macOS)

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR/judicial-system/backend"

echo "============================================"
echo "  安置帮教智能台账系统 - 一键启动"
echo "============================================"
echo

# ========== 查找 Python ==========
PYTHON_CMD=""

if command -v python3 &>/dev/null; then
    PYTHON_CMD="python3"
elif command -v python &>/dev/null; then
    PYTHON_CMD="python"
else
    echo "[错误] 未找到 Python，请先安装 Python 3.10+"
    echo "  Ubuntu/Debian: sudo apt install python3 python3-venv python3-pip"
    echo "  macOS: brew install python@3.12"
    exit 1
fi

echo "找到 Python: $PYTHON_CMD ($($PYTHON_CMD --version 2>&1))"

# ========== 创建虚拟环境 ==========
if [ ! -f ".venv/bin/python" ]; then
    echo
    echo "[1/3] 首次运行，正在创建虚拟环境..."
    $PYTHON_CMD -m venv .venv
    echo "虚拟环境创建完成"
fi

VENV_PYTHON=".venv/bin/python"
VENV_PIP=".venv/bin/pip"

# ========== 安装依赖 ==========
if [ ! -f ".venv/.deps_installed" ]; then
    echo
    echo "[2/3] 正在安装依赖（首次需要几分钟，请耐心等待）..."
    $VENV_PIP install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt -q
    touch .venv/.deps_installed
    echo "依赖安装完成"
fi

# ========== 创建配置文件 ==========
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "已创建默认配置文件 .env"
fi

# ========== 启动服务 ==========
echo
echo "[3/3] 启动服务..."
echo
echo "============================================"
echo "  系统已启动！"
echo
echo "  本机访问: http://localhost:8000"
echo "  局域网:   http://$(hostname -I 2>/dev/null | awk '{print $1}' || echo '本机IP'):8000"
echo "  默认账号: admin / admin123"
echo
echo "  首次登录请修改默认密码"
echo "  按 Ctrl+C 可停止服务"
echo "============================================"
echo

$VENV_PYTHON -m uvicorn app.main:app --host 0.0.0.0 --port 8000
