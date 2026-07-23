#!/usr/bin/env bash
#
# 安置帮教智能台账系统 — 一键启动脚本 (Linux / macOS)
# 用法: bash scripts/start.sh
#

set -euo pipefail

# ─── 颜色 ────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; CYAN='\033[0;36m'; NC='\033[0m'

info()  { echo -e "${CYAN}[INFO]${NC}  $*"; }
ok()    { echo -e "${GREEN}[ OK ]${NC}  $*"; }
warn()  { echo -e "${YELLOW}[WARN]${NC}  $*"; }
fail()  { echo -e "${RED}[FAIL]${NC}  $*"; exit 1; }

# ─── 定位项目根目录 ──────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
BACKEND_DIR="$PROJECT_ROOT/judicial-system/backend"

cd "$BACKEND_DIR"

# ─── 1. 检查 Python 版本 ─────────────────────────────────
info "检查 Python 版本 ..."

# 优先 python3，其次 python
PYTHON=""
for cmd in python3 python; do
    if command -v "$cmd" &>/dev/null; then
        PYTHON="$cmd"
        break
    fi
done
[[ -z "$PYTHON" ]] && fail "未找到 Python，请先安装 Python 3.10+"

PY_VERSION=$($PYTHON -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
PY_MAJOR=$(echo "$PY_VERSION" | cut -d. -f1)
PY_MINOR=$(echo "$PY_VERSION" | cut -d. -f2)

if [[ "$PY_MAJOR" -lt 3 ]] || { [[ "$PY_MAJOR" -eq 3 ]] && [[ "$PY_MINOR" -lt 10 ]]; }; then
    fail "Python 版本过低 ($PY_VERSION)，需要 >= 3.10"
fi
ok "Python $PY_VERSION ✓"

# ─── 2. 创建 / 激活虚拟环境 ──────────────────────────────
VENV_DIR="$BACKEND_DIR/.venv"

if [[ ! -d "$VENV_DIR" ]]; then
    info "创建虚拟环境 ($VENV_DIR) ..."
    $PYTHON -m venv "$VENV_DIR"
    ok "虚拟环境已创建"
else
    info "虚拟环境已存在，跳过创建"
fi

# 激活
# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"
ok "虚拟环境已激活"

# ─── 3. 安装依赖 ─────────────────────────────────────────
info "安装 Python 依赖 ..."
pip install --upgrade pip -q
pip install -r requirements.txt -q
ok "依赖安装完成"

# ─── 4. 初始化数据库（首次运行自动创建管理员）────────────
# FastAPI lifespan 中已包含 create_db_and_tables() 和 init_default_user()
# 这里只确保 data.db 文件可写
info "数据库将在服务启动时自动初始化 (含默认管理员 admin / admin123)"

# ─── 5. 启动 uvicorn ─────────────────────────────────────
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8000}"

echo ""
echo -e "${GREEN}══════════════════════════════════════════════════${NC}"
echo -e "${GREEN}  安置帮教智能台账系统 — 启动中 ...${NC}"
echo -e "${GREEN}══════════════════════════════════════════════════${NC}"
echo ""
echo -e "  🌐 后端 API:    ${CYAN}http://${HOST}:${PORT}${NC}"
echo -e "  📖 API 文档:    ${CYAN}http://${HOST}:${PORT}/docs${NC}"
echo -e "  🖥️  前端页面:    ${CYAN}用浏览器打开 judicial-system/frontend/index.html${NC}"
echo -e "  🔑 默认账号:    ${YELLOW}admin / admin123${NC}"
echo ""
echo -e "  按 ${RED}Ctrl+C${NC} 停止服务"
echo -e "${GREEN}══════════════════════════════════════════════════${NC}"
echo ""

exec uvicorn app.main:app --host "$HOST" --port "$PORT" --reload
