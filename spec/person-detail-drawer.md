# 人员详情侧边栏规格 — person-detail-drawer.md

> Spiral 1 · 详情 Drawer 布局、Tab 分区、操作按钮  
> 版本：0.1.0 · 作者：Frontend Agent · 日期：2026-07-22

---

## 1. 功能描述

人员详情侧边栏（Drawer）从列表页右侧滑出，展示单个人员的完整信息。采用 Tab 分区设计，将信息按业务维度拆分为三个标签页：

1. **基本信息**（Spiral 1 实现）— 人员身份、帮教信息、家庭信息
2. **走访记录**（Spiral 2 实现）— 本次先渲染占位 Tab
3. **修改历史**（Spiral 4 实现）— 本次先渲染占位 Tab

Drawer 提供编辑和新增走访的快捷操作按钮，底部常驻。

---

## 2. UI 原型

```
┌──────────────────────────────────────────────────────────────────┐
│  列表页（被 Drawer 覆盖部分变暗）                                │
│                                                                  │
│          ┌─ Drawer ────────────────────────────────────────┐    │
│          │  👤 张三 的详细信息                 [ ✕ 关闭 ]  │    │
│          │──────────────────────────────────────────────────│    │
│          │  [ 基本信息 ] [ 走访记录 ] [ 修改历史 ]         │    │
│          │──────────────────────────────────────────────────│    │
│          │                                                  │    │
│          │  ▍身份信息                                       │    │
│          │  ┌────────────────────────────────────────────┐  │    │
│          │  │ 姓    名：张三          性    别：男       │  │    │
│          │  │ 身份证号：3301021990...  出生日期：1990-01  │  │    │
│          │  │ 民    族：汉族          文化程度：高中     │  │    │
│          │  │ 户籍地址：浙江省杭州市上城区XX路XX号       │  │    │
│          │  │ 现住地址：浙江省杭州市西湖区XX路XX号       │  │    │
│          │  │ 联系电话：138****1234                      │  │    │
│          │  └────────────────────────────────────────────┘  │    │
│          │                                                  │    │
│          │  ▍帮教信息                                       │    │
│          │  ┌────────────────────────────────────────────┐  │    │
│          │  │ 帮教类别：刑满释放      当前状态：🟢 正常  │  │    │
│          │  │ 帮教起始：2025-07-01    帮教期限：2027-06-30│  │    │
│          │  │ 所属司法所：XX司法所    责任人：李四       │  │    │
│          │  │ 犯罪类型：盗窃          刑期：3年          │  │    │
│          │  │ 原判刑罚：有期徒刑      释放日期：2025-06-30│  │    │
│          │  └────────────────────────────────────────────┘  │    │
│          │                                                  │    │
│          │  ▍家庭信息                                       │    │
│          │  ┌────────────────────────────────────────────┐  │    │
│          │  │ 婚姻状况：已婚          家庭人口：3人      │  │    │
│          │  │ 家庭经济：一般          是否低保：否       │  │    │
│          │  │ 紧急联系人：张某某      关系：父亲         │  │    │
│          │  │ 联系电话：139****5678                      │  │    │
│          │  └────────────────────────────────────────────┘  │    │
│          │                                                  │    │
│          │──────────────────────────────────────────────────│    │
│          │  [ ✏️ 编辑 ]  [ ➕ 新增走访 ]  [ 📋 打印 ]      │    │
│          └──────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────┘
```

### 2.1 Drawer 规格

| 属性 | 值 |
|------|-----|
| 方向 | 从右侧滑入 |
| 宽度 | 680px（桌面端）/ 100%（移动端） |
| 遮罩 | 有，点击遮罩可关闭 |
| 关闭方式 | 点击 ✕ / 点击遮罩 / ESC 键 |
| 动画时长 | 300ms |
| z-index | 2000（高于表格） |
| 标题 | `{{ person.name }} 的详细信息` |

### 2.2 Tab 规格

| Tab | 标签名 | 内容 | Spiral |
|-----|--------|------|--------|
| 1 | 基本信息 | 身份 + 帮教 + 家庭 | Spiral 1 ✅ |
| 2 | 走访记录 | 走访列表（时间线） | Spiral 2（占位） |
| 3 | 修改历史 | 操作日志 | Spiral 4（占位） |

### 2.3 占位 Tab 设计

```vue
<!-- 走访记录 Tab 占位 -->
<template>
  <div class="placeholder-tab">
    <el-empty description="走访记录功能将在下一版本上线" />
  </div>
</template>

<!-- 修改历史 Tab 占位 -->
<template>
  <div class="placeholder-tab">
    <el-empty description="修改历史功能将在后续版本上线" />
  </div>
</template>
```

---

## 3. 信息分组布局

### 3.1 身份信息组

采用两列栅格布局（`el-row` + `el-col :span="12"`），每行两个字段：

| 字段 | 标签名 | 数据字段 | 格式化 |
|------|--------|----------|--------|
| 姓名 | 姓　　名 | `name` | — |
| 性别 | 性　　别 | `gender` | `male→男, female→女` |
| 身份证号 | 身份证号 | `idCard` | 脱敏：前6后4 |
| 出生日期 | 出生日期 | `birthDate` | `YYYY-MM-DD` |
| 民族 | 民　　族 | `ethnicity` | — |
| 文化程度 | 文化程度 | `education` | — |
| 户籍地址 | 户籍地址 | `registeredAddress` | 全宽（span=24） |
| 现住地址 | 现住地址 | `currentAddress` | 全宽（span=24） |
| 联系电话 | 联系电话 | `phone` | 脱敏：前3后4 |

### 3.2 帮教信息组

| 字段 | 标签名 | 数据字段 | 格式化 |
|------|--------|----------|--------|
| 帮教类别 | 帮教类别 | `category` | 枚举中文 |
| 当前状态 | 当前状态 | `status` | 色标组件 |
| 帮教起始 | 帮教起始 | `startDate` | `YYYY-MM-DD` |
| 帮教期限 | 帮教期限 | `endDate` | `YYYY-MM-DD`，临近到期标红 |
| 所属司法所 | 所属司法所 | `department` | — |
| 责任人 | 责任人 | `responsiblePerson` | — |
| 犯罪类型 | 犯罪类型 | `crimeType` | — |
| 刑期 | 刑　　期 | `sentence` | — |
| 原判刑罚 | 原判刑罚 | `originalSentence` | — |
| 释放日期 | 释放日期 | `releaseDate` | `YYYY-MM-DD` |

### 3.3 家庭信息组

| 字段 | 标签名 | 数据字段 | 格式化 |
|------|--------|----------|--------|
| 婚姻状况 | 婚姻状况 | `maritalStatus` | 枚举中文 |
| 家庭人口 | 家庭人口 | `familyCount` | 数字 + "人" |
| 家庭经济 | 家庭经济 | `economicStatus` | 枚举中文 |
| 是否低保 | 是否低保 | `isSubsistence` | 是/否 |
| 紧急联系人 | 紧急联系人 | `emergencyContact` | — |
| 关系 | 关　　系 | `emergencyRelation` | — |
| 联系电话 | 联系电话 | `emergencyPhone` | 脱敏 |

### 3.4 字段脱敏规则

| 字段 | 脱敏方式 | 示例 |
|------|----------|------|
| 身份证号 | 前6后4 | `330102********1234` |
| 手机号 | 前3后4 | `138****1234` |
| 户籍地址 | 保留省市，详细地址用`*` | `浙江省杭州市*****` |
| 现住地址 | 同上 | 同上 |

**注意**：管理员角色可查看完整信息，通过"显示完整信息"按钮切换。

---

## 4. 操作按钮

### 4.1 按钮定义

| 按钮 | 权限 | 行为 |
|------|------|------|
| ✏️ 编辑 | `person:edit` | 关闭 Drawer → 打开编辑表单（Spiral 1 用路由跳转） |
| ➕ 新增走访 | `visit:create` | 打开走访表单（Spiral 2 实现，Spiral 1 按钮置灰+tooltip 提示） |
| 📋 打印 | `person:view` | 打印当前人员信息（Spiral 3 实现，Spiral 1 按钮置灰） |

### 4.2 按钮布局

```
┌──────────────────────────────────────────────────┐
│  [ ✏️ 编辑 ]  [ ➕ 新增走访(即将上线) ]  [ 📋 打印(即将上线) ]  │
└──────────────────────────────────────────────────┘
```

- 按钮固定在 Drawer 底部，不随内容滚动
- 未实现的按钮使用 `disabled` + `el-tooltip`

---

## 5. 数据结构定义

### 5.1 人员详情（完整）

```typescript
interface PersonDetail {
  // 身份信息
  id: number;
  name: string;
  idCard: string;
  gender: 'male' | 'female';
  birthDate: string;            // YYYY-MM-DD
  ethnicity: string;
  education: string;            // 小学/初中/高中/大专/本科/硕士/博士
  registeredAddress: string;
  currentAddress: string;
  phone: string;

  // 帮教信息
  category: 'released_prisoner' | 'community_correction' | 'other';
  categoryLabel: string;
  status: 'normal' | 'warning' | 'abnormal' | 'released';
  statusLabel: string;
  startDate: string;
  endDate: string;
  department: string;
  departmentId: number;
  responsiblePerson: string;
  responsiblePersonId: number;
  crimeType: string;
  sentence: string;
  originalSentence: string;
  releaseDate: string;

  // 家庭信息
  maritalStatus: 'single' | 'married' | 'divorced' | 'widowed';
  maritalStatusLabel: string;
  familyCount: number;
  economicStatus: 'poor' | 'general' | 'good';
  economicStatusLabel: string;
  isSubsistence: boolean;
  emergencyContact: string;
  emergencyRelation: string;
  emergencyPhone: string;

  // 元数据
  createdAt: string;
  updatedAt: string;
  createdBy: string;
  updatedBy: string;
}
```

---

## 6. 接口需求

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 获取人员详情 | GET | `/api/persons/:id` | 返回完整人员信息 |
| 获取完整信息（脱敏解除） | GET | `/api/persons/:id/full` | 需 admin 权限 |

### 6.1 接口响应示例

```
GET /api/persons/1

Response 200:
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "name": "张三",
    "idCard": "330102199001011234",
    "gender": "male",
    "birthDate": "1990-01-01",
    "ethnicity": "汉族",
    "education": "高中",
    "registeredAddress": "浙江省杭州市上城区XX路XX号",
    "currentAddress": "浙江省杭州市西湖区XX路XX号",
    "phone": "13812341234",
    "category": "released_prisoner",
    "categoryLabel": "刑满释放",
    "status": "normal",
    "statusLabel": "正常",
    "startDate": "2025-07-01",
    "endDate": "2027-06-30",
    "department": "XX司法所",
    "departmentId": 1,
    "responsiblePerson": "李四",
    "responsiblePersonId": 5,
    "crimeType": "盗窃",
    "sentence": "3年",
    "originalSentence": "有期徒刑",
    "releaseDate": "2025-06-30",
    "maritalStatus": "married",
    "maritalStatusLabel": "已婚",
    "familyCount": 3,
    "economicStatus": "general",
    "economicStatusLabel": "一般",
    "isSubsistence": false,
    "emergencyContact": "张某某",
    "emergencyRelation": "父亲",
    "emergencyPhone": "13956785678",
    "createdAt": "2026-01-15T10:30:00Z",
    "updatedAt": "2026-07-01T14:20:00Z",
    "createdBy": "admin",
    "updatedBy": "operator1"
  }
}
```

---

## 7. 交互细节

### 7.1 打开/关闭行为

| 场景 | 行为 |
|------|------|
| 列表行点击 | 调用详情接口 → 打开 Drawer → 显示 loading |
| Drawer 已打开时点击另一行 | 先关闭动画 → 重新请求 → 打开 |
| 按 ESC | 关闭 Drawer |
| 点击遮罩 | 关闭 Drawer |
| 点击编辑 | 关闭 Drawer → 跳转编辑页 |

### 7.2 Loading 状态

```
Drawer 打开 → 显示骨架屏（Skeleton）→ 数据加载完成 → 渲染内容
```

骨架屏设计：3 个分组各显示 5 行灰色条块，模拟文字占位。

### 7.3 错误处理

| 场景 | 处理 |
|------|------|
| 接口超时 | `ElMessage.error('加载超时，请重试')` + 显示重试按钮 |
| 404（人员不存在） | `ElMessage.warning('人员信息不存在')` + 关闭 Drawer |
| 网络异常 | `ElMessage.error('网络异常，请检查连接')` |

---

## 8. 验收标准

| 编号 | 标准 |
|------|------|
| AC-1 | 点击列表行，Drawer 从右侧滑出，显示 loading |
| AC-2 | 数据加载完成后，三个分组信息正确显示 |
| AC-3 | 身份证号、手机号正确脱敏 |
| AC-4 | 管理员可点击"显示完整信息"查看未脱敏数据 |
| AC-5 | Tab 切换正常，走访记录和修改历史显示占位内容 |
| AC-6 | 编辑按钮根据权限显示/隐藏 |
| AC-7 | 新增走访按钮置灰，tooltip 提示"即将上线" |
| AC-8 | ESC / 点击遮罩 / 点击 ✕ 均可关闭 Drawer |
| AC-9 | 关闭后重新打开另一行，数据正确切换 |
| AC-10 | 骨架屏在数据加载期间正确显示 |
| AC-11 | 接口异常时显示友好错误提示 |

---

## 9. 测试用例清单

### 9.1 单元测试（Vitest）

| TC | 描述 | 预期 |
|----|------|------|
| UT-DD-01 | 脱敏函数 `maskPhone('13812341234')` | 返回 `'138****1234'` |
| UT-DD-02 | 脱敏函数 `maskAddress('浙江省杭州市西湖区XX路')` | 返回 `'浙江省杭州市*****'` |
| UT-DD-03 | 格式化函数 `formatGender('male')` | 返回 `'男'` |
| UT-DD-04 | 格式化函数 `formatMaritalStatus('married')` | 返回 `'已婚'` |
| UT-DD-05 | 色标组件渲染 `status='warning'` | 包含黄色标签 |

### 9.2 E2E 测试（Playwright）

| TC | 描述 | 预期 |
|----|------|------|
| E2E-DD-01 | 点击列表第一行 | Drawer 出现，内容加载 |
| E2E-DD-02 | 点击 ✕ 关闭 | Drawer 消失 |
| E2E-DD-03 | 按 ESC 关闭 | Drawer 消失 |
| E2E-DD-04 | 点击另一行 | 数据切换为新人物 |
| E2E-DD-05 | 切换到"走访记录"Tab | 显示占位内容 |
| E2E-DD-06 | 切换到"修改历史"Tab | 显示占位内容 |
| E2E-DD-07 | 管理员点击"显示完整信息" | 身份证号显示完整 |
| E2E-DD-08 | viewer 角色看不到编辑按钮 | 编辑按钮不渲染 |
| E2E-DD-09 | 网络断开时打开 Drawer | 显示错误提示 |
| E2E-DD-10 | 新增走访按钮 disabled | tooltip 提示"即将上线" |
