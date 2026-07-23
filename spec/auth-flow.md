# 用户认证流程规格 — auth-flow.md

> Spiral 1 · 登录、Token 管理、路由守卫、权限控制  
> 版本：0.1.0 · 作者：Frontend Agent · 日期：2026-07-22

---

## 1. 功能描述

本规格定义系统的用户认证完整流程。用户必须通过登录页验证身份后，才能访问系统内部页面。认证采用 JWT（JSON Web Token）双 Token 机制：Access Token 短期有效（2小时），Refresh Token 长期有效（7天），实现无感续期。

认证流程涵盖四个核心环节：

1. **登录页 UI** — 用户名 + 密码表单，支持记住我
2. **Token 管理** — 存储、自动刷新、过期处理
3. **路由守卫** — 全局拦截未认证请求
4. **权限控制** — 基于角色的菜单与按钮级权限

---

## 2. UI 原型 — 登录页

```
┌──────────────────────────────────────────────────────────────┐
│                                                              │
│                    ╔═══════════════════╗                      │
│                    ║   系统 LOGO       ║                      │
│                    ╚═══════════════════╝                      │
│                                                              │
│                 安置帮教智能台账系统                           │
│                 Resettlement Assistance Ledger                │
│                                                              │
│            ┌─────────────────────────────────┐               │
│            │  👤  用户名                      │               │
│            │  ┌───────────────────────────┐  │               │
│            │  │ 请输入用户名              │  │               │
│            │  └───────────────────────────┘  │               │
│            │                                 │               │
│            │  🔑  密码                       │               │
│            │  ┌───────────────────────────┐  │               │
│            │  │ 请输入密码           👁   │  │               │
│            │  └───────────────────────────┘  │               │
│            │                                 │               │
│            │  ☑ 记住我         忘记密码？    │               │
│            │                                 │               │
│            │  ┌───────────────────────────┐  │               │
│            │  │         登  录            │  │               │
│            │  └───────────────────────────┘  │               │
│            │                                 │               │
│            └─────────────────────────────────┘               │
│                                                              │
│                  版本号 v0.1.0 · 技术支持                     │
└──────────────────────────────────────────────────────────────┘
```

### 2.1 UI 规格

| 属性 | 值 |
|------|-----|
| 背景 | 渐变色（#667eea → #764ba2），或使用 pure-admin 默认背景图 |
| 登录卡片 | 居中，宽 420px，白色背景，圆角 12px，阴影 |
| 输入框 | Element-Plus `el-input`，前置图标，高度 44px |
| 登录按钮 | 全宽，`el-button type="primary"`，高度 44px |
| 记住我 | `el-checkbox`，勾选后 Token 写入 localStorage，否则写入 sessionStorage |
| 错误提示 | 输入框下方红色文字，登录失败时顶部 `ElNotification` |

### 2.2 交互流程

```
用户输入用户名密码 → 点击登录
  ├── 前端校验（非空 + 长度）→ 不通过 → 表单提示
  └── 校验通过 → 调用 POST /api/auth/login
      ├── 成功 → 存储 Token → 跳转 /ledger/list（或 redirect 参数指定的路径）
      └── 失败 → 显示错误提示（"用户名或密码错误"）
           └── 连续失败 5 次 → 显示图形验证码
```

---

## 3. Token 管理

### 3.1 Token 数据结构

```typescript
interface TokenPair {
  accessToken: string;      // JWT，有效期 2 小时
  refreshToken: string;     // JWT，有效期 7 天
  expiresIn: number;        // accessToken 过期时间戳（秒）
}
```

### 3.2 存储策略

| 场景 | 存储位置 | 说明 |
|------|----------|------|
| 勾选"记住我" | `localStorage` | 浏览器关闭后仍保持登录 |
| 未勾选"记住我" | `sessionStorage` | 关闭浏览器后 Token 清除 |

Key 命名：
- `ACCESS_TOKEN_KEY = 'abj_access_token'`
- `REFRESH_TOKEN_KEY = 'abj_refresh_token'`

### 3.3 自动刷新机制

```
Axios 响应拦截器检测到 401
  ├── 读取 refreshToken
  │   ├── refreshToken 不存在 → 跳转登录页
  │   └── refreshToken 存在 → 调用 POST /api/auth/refresh
  │       ├── 成功 → 更新 accessToken → 重放原请求
  │       └── 失败（refreshToken 也过期）→ 清除所有 Token → 跳转登录页
  └── 并发控制：使用 isRefreshing 标志 + 请求队列，避免多次刷新
```

### 3.4 并发刷新控制

```typescript
let isRefreshing = false;
let pendingRequests: Array<(token: string) => void> = [];

// 当收到 401 时：
if (!isRefreshing) {
  isRefreshing = true;
  const newToken = await refreshToken();
  isRefreshing = false;
  // 重放所有等待中的请求
  pendingRequests.forEach(cb => cb(newToken));
  pendingRequests = [];
  // 重放当前请求
  return service(originalRequest);
} else {
  // 将当前请求加入队列，等待新 token
  return new Promise(resolve => {
    pendingRequests.push((token: string) => {
      originalRequest.headers.Authorization = `Bearer ${token}`;
      resolve(service(originalRequest));
    });
  });
}
```

### 3.5 Token 过期处理优先级

```
1. 响应 401 → 尝试 refresh
2. 定时器：accessToken 剩余 < 5 分钟 → 主动刷新（提前续期）
3. 页面可见性变化（visibilitychange）→ 检查 token 是否过期
```

---

## 4. 路由守卫

### 4.1 守卫流程图

```
router.beforeEach((to, from, next) => {
  // 1. 设置页面标题
  document.title = to.meta.title || '安置帮教智能台账系统';

  // 2. 白名单路由直接放行
  if (WHITE_LIST.includes(to.path)) {
    return next();
  }

  // 3. 检查 Token
  const token = getToken();
  if (!token) {
    return next({ path: '/login', query: { redirect: to.fullPath } });
  }

  // 4. 检查是否已获取用户信息
  const userStore = useUserStore();
  if (!userStore.userInfo) {
    try {
      await userStore.fetchUserInfo();
      // 根据权限动态生成路由
      const routes = await usePermissionStore().generateRoutes(userStore.userInfo.roles);
      routes.forEach(route => router.addRoute(route));
      return next({ ...to, replace: true }); // 确保 addRoute 生效
    } catch {
      userStore.logout();
      return next('/login');
    }
  }

  // 5. 检查角色权限
  if (to.meta.roles && !to.meta.roles.some(r => userStore.userInfo.roles.includes(r))) {
    return next('/403');
  }

  next();
});
```

### 4.2 白名单

```typescript
const WHITE_LIST = ['/login', '/403', '/404', '/forgot-password'];
```

---

## 5. 权限控制

### 5.1 角色定义

| 角色 | 代码 | 说明 | 可访问页面 |
|------|------|------|-----------|
| 管理员 | `admin` | 全部权限 | 全部 |
| 操作员 | `operator` | 日常录入、走访 | 列表、表单、详情 |
| 查看者 | `viewer` | 只读 | 列表、详情（只读） |

### 5.2 权限粒度

```typescript
// 按钮级权限指令
const vPermission = {
  mounted(el: HTMLElement, binding: { value: string | string[] }) {
    const { value } = binding;
    const permissions = useUserStore().userInfo?.permissions || [];
    const hasPermission = Array.isArray(value)
      ? value.some(p => permissions.includes(p))
      : permissions.includes(value);
    if (!hasPermission) {
      el.parentNode?.removeChild(el);
    }
  },
};

// 使用方式：
// <el-button v-permission="'person:create'">新增人员</el-button>
// <el-button v-permission="['person:edit', 'person:create']">编辑</el-button>
```

### 5.3 权限码清单（Spiral 1 需要）

| 权限码 | 说明 |
|--------|------|
| `person:view` | 查看人员列表和详情 |
| `person:create` | 新增人员 |
| `person:edit` | 编辑人员信息 |
| `person:delete` | 删除人员（Spiral 3） |
| `visit:create` | 新增走访记录（Spiral 2） |
| `export:person` | 导出人员数据（Spiral 3） |

---

## 6. 数据结构定义

### 6.1 登录请求

```typescript
interface LoginRequest {
  username: string;    // 4-20 位，字母数字下划线
  password: string;    // 6-32 位
  captcha?: string;    // 连续失败 5 次后必填
  captchaId?: string;  // 验证码 ID
}
```

### 6.2 登录响应

```typescript
interface LoginResponse {
  accessToken: string;
  refreshToken: string;
  expiresIn: number;           // 秒
  userInfo: {
    id: number;
    username: string;
    realName: string;
    avatar: string;
    roles: string[];
    permissions: string[];
  };
}
```

### 6.3 用户信息

```typescript
interface UserInfo {
  id: number;
  username: string;
  realName: string;
  avatar: string;
  phone: string;
  department: string;     // 所属部门/司法所
  roles: string[];
  permissions: string[];
  lastLoginAt: string;    // ISO 8601
}
```

---

## 7. 接口需求

| 接口 | 方法 | 路径 | 请求体 | 响应 | 说明 |
|------|------|------|--------|------|------|
| 登录 | POST | `/api/auth/login` | `LoginRequest` | `LoginResponse` | 失败返回 code !== 0 |
| 刷新 Token | POST | `/api/auth/refresh` | `{ refreshToken: string }` | `{ accessToken: string, expiresIn: number }` | 仅刷新 accessToken |
| 获取用户信息 | GET | `/api/auth/me` | — | `UserInfo` | 需 Authorization header |
| 退出登录 | POST | `/api/auth/logout` | — | `{ success: boolean }` | 服务端清除 session |
| 获取验证码 | GET | `/api/auth/captcha` | — | `{ captchaId: string, image: string }` | 连续失败后触发 |

---

## 8. 验收标准

| 编号 | 标准 |
|------|------|
| AC-1 | 登录页表单校验：空用户名/密码提示错误，格式不合法提示错误 |
| AC-2 | 登录成功后跳转到 `/ledger/list` 或 `redirect` 参数指定路径 |
| AC-3 | Token 存储在 localStorage（记住我）或 sessionStorage（未勾选） |
| AC-4 | 刷新页面后登录态保持，不重新登录 |
| AC-5 | Access Token 过期后自动用 Refresh Token 续期，用户无感知 |
| AC-6 | Refresh Token 也过期后，跳转登录页 |
| AC-7 | 未登录访问 `/ledger/list` 自动重定向到 `/login` |
| AC-8 | 登录后重定向回原来想访问的页面 |
| AC-9 | `viewer` 角色看不到"新增"和"编辑"按钮 |
| AC-10 | 退出登录后清除所有 Token 和用户状态 |
| AC-11 | 连续登录失败 5 次后出现验证码输入框 |

---

## 9. 测试用例清单

### 9.1 单元测试（Vitest）

| TC | 描述 | 预期 |
|----|------|------|
| UT-AUTH-01 | 存储 Token 到 localStorage | getItem 能读回 |
| UT-AUTH-02 | 存储 Token 到 sessionStorage | getItem 能读回 |
| UT-AUTH-03 | 清除 Token | localStorage 和 sessionStorage 对应 key 均为 null |
| UT-AUTH-04 | 解析 JWT 中的过期时间 | 返回正确的 timestamp |
| UT-AUTH-05 | Token 过期检测 | isExpired() 对过期 token 返回 true |
| UT-AUTH-06 | useUserStore login action | state 更新正确 |
| UT-AUTH-07 | useUserStore logout action | state 清空，Token 清除 |
| UT-AUTH-08 | 权限指令 v-permission | 有权限元素保留，无权限元素移除 |
| UT-AUTH-09 | 401 拦截器触发刷新 | 调用 refresh 接口并重放原请求 |
| UT-AUTH-10 | 并发多个 401 | 仅调用一次 refresh，所有请求重放 |

### 9.2 E2E 测试（Playwright）

| TC | 描述 | 预期 |
|----|------|------|
| E2E-AUTH-01 | 访问登录页 | 表单正常渲染 |
| E2E-AUTH-02 | 空表单点击登录 | 显示校验错误 |
| E2E-AUTH-03 | 错误密码登录 | 显示"用户名或密码错误" |
| E2E-AUTH-04 | 正确凭证登录 | 跳转到 /ledger/list |
| E2E-AUTH-05 | 勾选记住我后登录 | Token 在 localStorage |
| E2E-AUTH-06 | 未勾选记住我登录 | Token 在 sessionStorage |
| E2E-AUTH-07 | 刷新页面 | 仍保持登录态 |
| E2E-AUTH-08 | 点击退出登录 | 跳转到 /login，Token 清除 |
| E2E-AUTH-09 | 用 viewer 账号登录 | 看不到新增/编辑按钮 |
| E2E-AUTH-10 | 直接访问 /ledger/list（未登录） | 重定向到 /login |
| E2E-AUTH-11 | 登录后访问无权限页面 | 跳转到 /403 |
