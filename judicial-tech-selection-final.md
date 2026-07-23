# 安置帮教"智能台账"系统 — 最终技术选型

> 讨论参与：全栈技术负责人、前端工程师、Python后端工程师
> 日期：2026-07-22

---

## 🎯 最终推荐技术栈

| 层级 | 选型 | GitHub | 一句话理由 |
|------|------|--------|-----------|
| **前端框架** | vue-pure-admin (thin精简版) | [pure-admin/pure-admin-thin](https://github.com/pure-admin/pure-admin-thin) | brotli压缩后 **< 350KB**，碾压竞品 |
| **前端UI** | Element-Plus | [element-plus/element-plus](https://github.com/element-plus/element-plus) | Drawer侧边栏、Descriptions详情展示开箱即用 |
| **CRUD框架** | FastCrud | [fast-crud/fast-crud](https://github.com/fast-crud/fast-crud) | 配置化开发CRUD，代码量减少60% |
| **后端框架** | FastAPI | [tiangolo/fastapi](https://github.com/tiangolo/fastapi) | 常驻内存50-60MB，异步支持 |
| **ORM** | SQLModel | [tiangolo/sqlmodel](https://github.com/tiangolo/sqlmodel) | 一个模型同时定义DB表+API结构 |
| **数据库** | SQLite (WAL模式) | 内置 | 零运维，6人场景绰绰有余 |
| **管理后台** | SQLAdmin | [aminalaee/sqladmin](https://github.com/aminalaee/sqladmin) | 几行代码生成CRUD管理界面 |
| **用户认证** | FastAPI-Users | [fastapi-users/fastapi-users](https://github.com/fastapi-users/fastapi-users) | 登录、权限、角色开箱即用 |
| **OCR引擎** | RapidOCR | [RapidAI/RapidOCR](https://github.com/RapidAI/RapidOCR) | 无需PaddlePaddle，pip一键安装 |
| **Excel导出** | openpyxl | [theorchard/openpyxl](https://github.com/theorchard/openpyxl) | Python Excel读写标准库 |

---

## 📊 资源占用验证（4GB内存够不够用）

| 组件 | 内存占用 | 说明 |
|------|---------|------|
| Windows 10 系统 | ~1.5GB | 基础占用 |
| FastAPI 后端 | ~50-60MB | 常驻 |
| SQLite | ~5MB | 文件级数据库 |
| Chrome 浏览器 | ~500MB | 打开前端页面 |
| RapidOCR 推理 | ~200MB | **按需启动，用完释放** |
| **合计** | **~2.3GB** | **剩余 1.7GB 余量** ✅ |

---

## 🔍 前端选型对比

| 项目 | Star | 打包体积 | 适配低配 | 推荐 |
|------|------|---------|---------|------|
| **vue-pure-admin thin** | 17k+ | **350KB** (brotli) | ✅ 完美 | ⭐ 首推 |
| vue3-element-admin | 5k+ | ~5MB | ⚠️ 偏大 | 备选 |
| RuoYi-Vue3 | 5k+ | ~8-10MB | ❌ 太重 | 不推荐 |

**vue-pure-admin 胜出原因：**
- 精简版打包 350KB，竞品 5-10MB，差距 20 倍
- 内置 Drawer 组件，天然适合"列表+侧边栏"布局
- Element-Plus 深度封装，表单/表格组件丰富
- 中文文档和B站教程在国内 Vue3 管理模板中排第一

---

## 🐍 后端选型对比

| 方案 | Star | 常驻内存 | API文档 | 异步 | 推荐 |
|------|------|---------|---------|------|------|
| **FastAPI + SQLModel** | 80k+ | **50-60MB** | ✅ 自动生成 | ✅ 原生 | ⭐ 首推 |
| Flask + SQLAlchemy | 70k+ | ~40-50MB | ❌ 需插件 | ❌ 同步 | 备选 |
| FastapiVue3Admin | <1k | ~80MB+ | ✅ | ✅ | 不推荐（太小众） |

**FastAPI 胜出原因：**
- SQLModel 一个模型 = 数据库表 + Pydantic校验 + API响应结构，代码量最少
- 自动生成 OpenAPI/Swagger 文档，前端对接省心
- 原生异步，OCR 任务不阻塞其他请求
- SQLAdmin 几行代码生成管理后台

---

## 👁️ OCR方案对比

| 方案 | Star | 安装难度 | 中文准确率 | 内存占用 | 推荐 |
|------|------|---------|-----------|---------|------|
| **RapidOCR** | 4k+ | ⭐ pip一键 | ≈PaddleOCR | **150-250MB** | ⭐ 首推 |
| PaddleOCR | 45k+ | ⭐⭐⭐ 需PaddlePaddle | 最高 | 300-500MB | 备选 |
| EasyOCR | 24k+ | ⭐ pip一键 | 不如上两者 | 400MB+ | 不推荐 |

**RapidOCR 胜出原因：**
- 基于 PaddleOCR 模型 + ONNXRuntime 推理，**无需安装 PaddlePaddle 框架**
- `pip install rapidocr-onnxruntime` 一行搞定
- 中文识别准确率与 PaddleOCR 持平（用的同一套 PP-OCRv3/v4 模型）
- 按需 import，不用不占内存

---

## ❌ 司法/帮教管理开源项目搜索结果

在 GitHub 上全面搜索后结论：**不存在可直接使用的开源项目。**

- 国内司法系统基本都是政府招标定制开发，源码不开源
- GitHub 上的 `case management` 项目是律师事务所用的，与安置帮教场景差异大
- 社区矫正相关系统（"矫务通"等）是商业产品

**但好消息是：** 这个系统本质就是"带OCR的智能Excel"，用上面的框架组合搭建，核心业务代码量不大。

---

## 🏗️ 架构图

```
┌─────────────────────────────────────────────────┐
│                   浏览器 (Chrome/Edge)            │
│  ┌─────────────────────────────────────────────┐ │
│  │  vue-pure-admin thin + Element-Plus         │ │
│  │  ┌──────────┬────────────────────────────┐  │ │
│  │  │ 人员列表  │  详情侧边栏 (Drawer)       │  │ │
│  │  │ 搜索筛选  │  - 基本信息 (Descriptions) │  │ │
│  │  │ 颜色标注  │  - 走访记录 (Timeline)     │  │ │
│  │  │ 分页排序  │  - 修改历史               │  │ │
│  │  │          │  - 扫描件预览             │  │ │
│  │  └──────────┴────────────────────────────┘  │ │
│  └─────────────────────────────────────────────┘ │
└───────────────────────┬─────────────────────────┘
                        │ REST API
┌───────────────────────┴─────────────────────────┐
│              FastAPI (Python 后端)                 │
│  ┌───────────┬───────────┬───────────────────┐  │
│  │ 用户认证   │ CRUD API  │ OCR服务           │  │
│  │FastAPI-   │ SQLModel  │ RapidOCR          │  │
│  │Users      │ +SQLAdmin │ (按需加载)         │  │
│  └───────────┴───────────┴───────────────────┘  │
│  ┌───────────────────────────────────────────┐  │
│  │           SQLite (data.db)                 │  │
│  │  persons / visits / edit_logs / users      │  │
│  └───────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
```

---

## ⏱️ 预计开发工作量

| 模块 | 工作量 | 说明 |
|------|--------|------|
| 前端脚手架搭建 | 2天 | thin版裁剪+配置 |
| 人员台账(33字段表单) | 5天 | 必填校验、联动逻辑 |
| 人员列表+详情侧边栏 | 3天 | Drawer + Descriptions |
| 扫描入库(OCR) | 5天 | 上传→RapidOCR→表单预填→确认 |
| 走访记录模块 | 3天 | 表单+列表+照片上传 |
| 到期提醒(颜色标注) | 2天 | 表格行样式+定时检查 |
| 搜索筛选 | 2天 | 综合搜索+多条件组合 |
| 季度统计+Excel导出 | 3天 | 统计图表+openpyxl导出 |
| 修改留痕 | 2天 | 字段级变更记录 |
| 用户认证+权限 | 2天 | FastAPI-Users集成 |
| 测试+部署 | 3天 | 单机部署脚本 |
| **总计** | **约32人天** | **1人约1.5个月** |

---

## ⚠️ 风险提示

1. **OCR准确率**：扫描件质量差（模糊、歪斜、手写）时准确率下降，人工确认环节必须有
2. **SQLite并发**：6人同时写入偶尔有锁等待，WAL模式可解决
3. **Windows部署**：RapidOCR在Windows上偶尔有DLL问题，建议用Python 3.10/3.11
4. **4GB内存**：浏览器+后端+OCR同时运行时内存紧张，OCR处理完应立即释放引擎

---

*报告完毕。以上方案在满足6人低配办公场景的前提下，最大化利用了成熟开源项目的能力。*
