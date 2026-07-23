# 安置帮教智能台账系统

> 面向基层司法所的安置帮教人员信息化管理平台，支持人员台账、走访记录、OCR 识别、数据导出等功能。

## ✨ 功能列表

| 模块 | 功能 |
|------|------|
| **用户管理** | 登录认证、JWT 双 Token、角色权限（所长/司法助理员/社工） |
| **人员台账** | 人员信息 CRUD、多条件搜索、分页浏览 |
| **走访记录** | 走访登记、关联人员、时间线查看 |
| **文件管理** | 文件上传/下载、按人员归档 |
| **OCR 识别** | 身份证/图片文字识别（RapidOCR） |
| **数据导出** | Excel 导出（openpyxl） |
| **操作日志** | 关键操作审计追踪 |
| **API 文档** | 自动生成 Swagger / ReDoc |

## 🚀 快速启动（3 步）

### 方式一：本地启动

```bash
# 1. 克隆项目
git clone <repo-url> && cd judicial-system-project

# 2. 一键启动（自动创建虚拟环境、安装依赖、启动服务）
bash scripts/start.sh

# 3. 浏览器访问
# 前端页面: http://localhost:8000/frontend/index.html
# API 文档: http://localhost:8000/docs
```

### 方式二：Docker 启动

```bash
# 1. 构建并启动
docker compose up -d

# 2. 查看日志
docker compose logs -f

# 3. 访问
# http://localhost:8000/docs
```

### 方式三：手动启动

```bash
cd judicial-system/backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 📖 API 文档

服务启动后访问：

| 地址 | 说明 |
|------|------|
| `http://localhost:8000/docs` | Swagger UI（交互式文档） |
| `http://localhost:8000/redoc` | ReDoc（阅读式文档） |
| `http://localhost:8000/openapi.json` | OpenAPI Schema |

## 🔑 默认账号

| 用户名 | 密码 | 角色 |
|--------|------|------|
| `admin` | `admin123` | 所长 (director) |

> ⚠️ **首次部署后请立即修改默认密码！**

## 🛠️ 技术栈

**后端**
- Python 3.10+
- FastAPI — 高性能 Web 框架
- SQLModel — ORM（基于 SQLAlchemy + Pydantic）
- SQLite — 轻量级数据库（单文件，无需额外安装）
- python-jose — JWT 认证
- bcrypt — 密码哈希
- RapidOCR — OCR 文字识别
- openpyxl — Excel 导出

**前端**
- Vue 3（CDN 引入）
- Element Plus — UI 组件库
- 单 HTML 文件，零构建
- 直接用浏览器打开 `judicial-system/frontend/index.html` 即可使用

## 📁 项目结构

```
judicial-system-project/
├── README.md                         # 本文件
├── Dockerfile                        # Docker 镜像定义
├── docker-compose.yml                # Docker Compose 编排
├── scripts/
│   ├── start.sh                      # Linux/Mac 一键启动
│   ├── start.bat                     # Windows 一键启动
│   └── judicial-system.service       # systemd 服务文件
└── judicial-system/
    ├── backend/
    │   ├── app/
    │   │   ├── main.py               # FastAPI 入口
    │   │   ├── core/
    │   │   │   ├── config.py         # 配置（pydantic-settings）
    │   │   │   ├── database.py       # 数据库连接
    │   │   │   └── security.py       # JWT / 密码工具
    │   │   ├── api/
    │   │   │   ├── auth.py           # 认证接口
    │   │   │   ├── persons.py        # 人员管理
    │   │   │   ├── visits.py         # 走访记录
    │   │   │   ├── files.py          # 文件管理
    │   │   │   ├── ocr.py            # OCR 识别
    │   │   │   └── deps.py           # 依赖注入
    │   │   ├── models/               # 数据模型
    │   │   └── schemas/              # 请求/响应模型
    │   ├── tests/                    # 测试用例 (38 个)
    │   ├── uploads/                  # 上传文件存储
    │   ├── data.db                   # SQLite 数据库
    │   ├── requirements.txt          # Python 依赖
    │   ├── .env.example              # 环境变量模板
    │   └── seed_data.py              # 测试数据生成
    └── frontend/
        └── index.html                # 前端单页应用
```

## 🖥️ 部署方式

### 本地开发

```bash
bash scripts/start.sh          # Linux/Mac
scripts\start.bat               # Windows
```

启动后自动进入 `--reload` 模式，修改代码后自动重启。

### Linux 服务器（systemd）

```bash
# 1. 复制项目到 /opt
sudo cp -r judicial-system-project /opt/judicial-system

# 2. 创建虚拟环境并安装依赖
cd /opt/judicial-system/judicial-system/backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 3. 复制服务文件
sudo cp scripts/judicial-system.service /etc/systemd/system/

# 4. 创建 .env 配置
cp .env.example .env
# 编辑 .env，修改 SECRET_KEY 等配置

# 5. 设置权限
sudo useradd -r -s /bin/false www-data 2>/dev/null || true
sudo chown -R www-data:www-data /opt/judicial-system

# 6. 启动服务
sudo systemctl daemon-reload
sudo systemctl enable judicial-system
sudo systemctl start judicial-system

# 7. 查看状态
sudo systemctl status judicial-system
sudo journalctl -u judicial-system -f
```

### Docker 部署

```bash
# 构建并启动
docker compose up -d

# 查看日志
docker compose logs -f

# 停止
docker compose down

# 更新（重新构建）
docker compose up -d --build
```

## ⚙️ 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `APP_NAME` | 安置帮教智能台账系统 | 应用名称 |
| `DEBUG` | `true` | 调试模式 |
| `SECRET_KEY` | *(需修改)* | JWT 密钥，**生产环境必须修改** |
| `DATABASE_URL` | `sqlite:///./data.db` | 数据库连接字符串 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `120` | Access Token 过期时间（分钟） |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Refresh Token 过期时间（天） |
| `UPLOAD_DIR` | `./uploads` | 文件上传目录 |
| `MAX_FILE_SIZE_MB` | `20` | 最大上传文件大小（MB） |

## 🧪 运行测试

```bash
cd judicial-system/backend
pip install pytest httpx
pytest -v
```

## 📄 许可证

内部项目，仅供司法行政系统使用。
