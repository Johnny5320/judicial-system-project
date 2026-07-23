# 前端脚手架规格 — frontend-scaffold.md

> Spiral 1 · 基于 vue-pure-admin thin + Element-Plus + FastCrud  
> 版本：0.1.0 · 作者：Frontend Agent · 日期：2026-07-22

---

## 1. 功能描述

本规格定义"安置帮教智能台账系统"前端项目的脚手架层。脚手架不承载业务逻辑，而是为后续 Spiral 提供统一的工程基础：项目结构、路由、状态管理、HTTP 请求封装、开发规范。所有业务页面均在脚手架之上开发，脚手架本身保持稳定、可升级。

技术选型已锁定：

| 层级 | 选型 | 说明 |
|------|------|------|
| 框架 | Vue 3.4+ (Composition API) | 纯 `<script setup>` 风格 |
| 管理模板 | vue-pure-admin thin | 裁剪后的轻量版本，去除不需要的示例页面 |
| UI 库 | Element-Plus 2.x | 按需引入（unplugin-vue-components） |
| 表格/表单 | FastCrud | 基于 Element-Plus 的 CRUD 表格方案 |
| HTTP | Axios | 统一拦截、Token 注入 |
| 状态管理 | Pinia | 按模块拆分 store |
| 构建 | Vite 5 | 自带 HMR、TypeScript 支持 |
| 包管理 | pnpm | monorepo 友好 |
| 代码规范 | ESLint + Prettier + Husky | Conventional Commits 强制 |

---

## 2. 项目结构设计

```
src/
├── api/                    # 后端接口定义（按模块拆分）
│   ├── auth.ts             # 认证相关接口
│   ├── person.ts           # 人员台账接口
│   └── request.ts          # Axios 实例 + 拦截器
│
├── assets/                 # 静态资源
│   ├── icons/              # SVG 图标
│   └── images/             # 图片
│
├── components/             # 全局公共组件
│   ├── ColorTag.vue        # 状态色标组件
│   ├── DetailDrawer.vue    # 通用详情抽屉壳
│   └── SearchBar.vue       # 通用搜索栏
│
├── layouts/                # 布局（继承自 pure-admin）
│   └── ...                 # 保持 thin 默认布局
│
├── router/                 # 路由
│   ├── index.ts            # 路由实例
│   ├── modules/            # 业务路由模块
│   │   ├── auth.ts         # 登录/注册路由
│   │   └── ledger.ts       # 台账相关路由
│   └── guard.ts            # 路由守卫（认证 + 权限）
│
├── store/                  # Pinia Store
│   ├── index.ts            # store 实例
│   ├── modules/
│   │   ├── user.ts         # 用户信息 + Token
│   │   ├── app.ts          # 应用全局状态（侧栏、主题）
│   │   └── permission.ts   # 权限路由表
│   └── types.ts            # Store 类型定义
│
├── styles/                 # 全局样式
│   ├── variables.scss      # CSS 变量（主题色、间距）
│   └── reset.scss          # 样式重置
│
├── utils/                  # 工具函数
│   ├── auth.ts             # Token 存取（localStorage 封装）
│   ├── validate.ts         # 表单校验工具（身份证校验等）
│   └── format.ts           # 日期、性别等格式化
│
├── views/                  # 页面视图
│   ├── login/
│   │   └── index.vue       # 登录页
│   ├── ledger/
│   │   ├── list.vue        # 人员台账列表
│   │   ├── detail-drawer.vue   # 详情侧边栏
│   │   └── person-form.vue     # 人员录入/编辑表单
│   └── error/              # 403 / 404 页面
│
├── App.vue
└── main.ts
```

### 2.1 目录命名规范

| 类型 | 规范 | 示例 |
|------|------|------|
| 目录 | kebab-case | `person-form/`、`detail-drawer/` |
| Vue 组件 | PascalCase 文件名 | `ColorTag.vue`、`SearchBar.vue` |
| Store 模块 | camelCase | `user.ts`、`permission.ts` |
| API 模块 | camelCase | `auth.ts`、`person.ts` |
| 常量/枚举 | UPPER_SNAKE_CASE | `TOKEN_KEY`、`STATUS_ENUM` |

### 2.2 TypeScript 约定

- 所有 `.vue` 文件使用 `<script setup lang="ts">`
- API 返回值定义完整 interface，禁止 `any`
- Props 使用 `defineProps<{}>()` 泛型写法
- Store 使用 `defineStore()` + `Setup Store` 模式

---

## 3. 路由规划

### 3.1 路由表

```typescript
// 不需要登录即可访问
const publicRoutes = [
  { path: '/login', name: 'Login', component: () => import('@/views/login/index.vue'), meta: { title: '登录' } },
  { path: '/403', name: 'Forbidden', component: () => import('@/views/error/403.vue') },
  { path: '/404', name: 'NotFound', component: () => import('@/views/error/404.vue') },
];

// 需要认证的业务路由
const authRoutes = [
  {
    path: '/ledger',
    name: 'Ledger',
    redirect: '/ledger/list',
    meta: { title: '人员台账', icon: 'ep:user' },
    children: [
      {
        path: 'list',
        name: 'PersonList',
        component: () => import('@/views/ledger/list.vue'),
        meta: { title: '人员列表', auth: ['admin', 'operator', 'viewer'] },
      },
    ],
  },
];
```

### 3.2 路由守卫流程

```
路由跳转 → guard.ts
  ├── 目标是公开路由？ → 放行
  ├── 本地有 Token？
  │   ├── Token 未过期 → 放行
  │   ├── Token 过期但有 RefreshToken → 静默刷新 → 放行
  │   └── 都过期 → 清除状态 → 重定向 /login
  └── 无 Token → 重定向 /login
```

---

## 4. 状态管理设计（Pinia）

### 4.1 Store 模块划分

| Store | 职责 | 持久化 |
|-------|------|--------|
| `useUserStore` | 用户信息、Token、角色 | localStorage（Token） |
| `useAppStore` | 侧栏折叠、主题、语言 | localStorage |
| `usePermissionStore` | 动态路由表、按钮权限 | 内存（登录后刷新） |

### 4.2 useUserStore 核心结构

```typescript
interface UserState {
  token: string | null;
  refreshToken: string | null;
  userInfo: {
    id: number;
    username: string;
    realName: string;
    avatar: string;
    roles: string[];     // ['admin'] | ['operator'] | ['viewer']
    permissions: string[]; // ['person:create', 'person:edit', ...]
  } | null;
}
```

---

## 5. API 请求封装（Axios）

### 5.1 实例配置

```typescript
const service = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
});
```

### 5.2 请求拦截器

```
请求发出前：
  1. 从 useUserStore 读取 token
  2. 注入 Authorization: Bearer <token>
  3. 如果是文件上传，移除 Content-Type（让浏览器自动设置 multipart）
```

### 5.3 响应拦截器

```
响应返回后：
  ├── HTTP 200 + code === 0 → 返回 data
  ├── HTTP 200 + code !== 0 → ElMessage.error(msg) → reject
  ├── HTTP 401 → 尝试 refresh token → 成功则重放原请求
  │           → 失败则清空 token → 跳转 /login
  ├── HTTP 403 → 跳转 /403
  └── HTTP 500 → ElMessage.error('服务器异常') → reject
```

### 5.4 统一响应格式

```typescript
interface ApiResponse<T = any> {
  code: number;    // 0 = 成功，非 0 = 错误码
  message: string;
  data: T;
}

interface PaginatedData<T> {
  list: T[];
  total: number;
  page: number;
  pageSize: number;
}
```

### 5.5 接口需求（脚手架层）

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 登录 | POST | `/api/auth/login` | 返回 token + refreshToken |
| 刷新 Token | POST | `/api/auth/refresh` | 传 refreshToken，返回新 token |
| 获取用户信息 | GET | `/api/auth/me` | 返回用户信息 + 权限列表 |
| 退出登录 | POST | `/api/auth/logout` | 清除服务端 session |

---

## 6. 验收标准

| 编号 | 标准 | 验证方式 |
|------|------|----------|
| AC-1 | `pnpm dev` 启动无报错，浏览器可访问 | 手动验证 |
| AC-2 | 登录页渲染正常，表单可交互 | 手动验证 |
| AC-3 | 路由守卫生效：未登录访问 `/ledger/list` 被重定向到 `/login` | E2E 测试 |
| AC-4 | Token 存入 localStorage，刷新页面后登录态保持 | 手动验证 |
| AC-5 | Axios 拦截器正确注入 Authorization header | 单元测试 |
| AC-6 | 401 响应触发 Token 刷新或跳转登录 | 单元测试 |
| AC-7 | ESLint + Prettier 无报错 | CI 检查 |
| AC-8 | Conventional Commits 格式由 Husky + commitlint 强制 | CI 检查 |

---

## 7. 测试用例清单

### 7.1 单元测试（Vitest）

| TC | 描述 | 预期 |
|----|------|------|
| UT-SF-01 | Axios 请求拦截器注入 token | 请求 header 包含 `Authorization: Bearer xxx` |
| UT-SF-02 | Axios 响应拦截器处理 401 | 自动调用 refresh 接口并重放 |
| UT-SF-03 | Axios 响应拦截器处理业务错误 | 返回 reject 并触发 ElMessage |
| UT-SF-04 | useUserStore 登录/登出 | state 正确变更 |
| UT-SF-05 | Token 工具函数存/取/清除 | localStorage 操作正确 |

### 7.2 E2E 测试（Playwright）

| TC | 描述 | 预期 |
|----|------|------|
| E2E-SF-01 | 访问 / 自动跳转 /login | URL 变为 /login |
| E2E-SF-02 | 未登录访问 /ledger/list | 重定向到 /login |
| E2E-SF-03 | 登录成功后跳转 /ledger/list | URL 变为 /ledger/list |

---

## 8. Git 分支与提交规范

```
分支命名：feature/scaffold
提交格式：<type>(<scope>): <description>

示例：
  feat(router): add route guard with token validation
  feat(api): setup axios instance with interceptors
  feat(store): create user and permission stores
  chore(deps): install element-plus and fast-crud
  test(auth): add unit tests for token management
```
