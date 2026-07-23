# 人员录入表单规格 — person-form.md

> Spiral 1 · 分步表单、校验规则、身份证联动、草稿逻辑  
> 版本：0.1.0 · 作者：Frontend Agent · 日期：2026-07-22

---

## 1. 功能描述

人员录入表单用于新增和编辑安置帮教人员信息。表单采用分步设计（Step），将大量字段按业务逻辑拆分为三个步骤，降低用户填写负担：

1. **第一步：基本信息** — 身份识别核心字段
2. **第二步：帮教信息** — 帮教类别、期限、责任人等
3. **第三步：家庭信息** — 婚姻、经济、紧急联系人

表单支持：
- 分步填写，每步独立校验
- 从身份证号自动推算性别、出生日期
- 实时字段校验 + 提交时全量校验
- 保存草稿（本地 localStorage）
- 新增/编辑两种模式

---

## 2. UI 原型

### 2.1 分步导航

```
┌────────────────────────────────────────────────────────────────┐
│                                                                │
│  新增人员                                           [ ✕ 关闭 ] │
│                                                                │
│  ┌─ 步骤条 ─────────────────────────────────────────────────┐ │
│  │  ① 基本信息 ─────── ② 帮教信息 ─────── ③ 家庭信息      │ │
│  │     ●──────────────────○──────────────────○              │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                │
│  ┌─ 表单内容 ───────────────────────────────────────────────┐ │
│  │                                                          │ │
│  │  （当前步骤的表单内容）                                   │ │
│  │                                                          │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                │
│  ┌─ 操作栏 ─────────────────────────────────────────────────┐ │
│  │  [ 💾 保存草稿 ]              [ 上一步 ] [ 下一步/提交 ] │ │
│  └──────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────┘
```

### 2.2 步骤 1：基本信息

```
┌──────────────────────────────────────────────────────────────┐
│  ▍身份信息                                                    │
│                                                              │
│  身份证号 *  ┌──────────────────────────────────────┐        │
│              │ 请输入18位身份证号                    │        │
│              └──────────────────────────────────────┘        │
│              💡 输入后将自动填充性别和出生日期                │
│                                                              │
│  姓    名 *  ┌──────────────────┐  性    别 * ┌──────────┐  │
│              │ 请输入姓名        │             │ 男 / 女  │  │
│              └──────────────────┘             └──────────┘  │
│                                                              │
│  出生日期 *  ┌──────────────────┐  民    族 * ┌──────────┐  │
│              │ YYYY-MM-DD  📅   │             │ 汉族  ▼  │  │
│              └──────────────────┘             └──────────┘  │
│                                                              │
│  文化程度    ┌──────────────────┐  联系电话   ┌──────────┐  │
│              │ 高中         ▼   │             │ 手机号    │  │
│              └──────────────────┘             └──────────┘  │
│                                                              │
│  户籍地址 *  ┌──────────────────────────────────────────┐    │
│              │ 省/市/区 + 详细地址                       │    │
│              └──────────────────────────────────────────┘    │
│                                                              │
│  现住地址 *  ┌──────────────────────────────────────────┐    │
│              │ [ ] 同户籍地址                            │    │
│              │ 省/市/区 + 详细地址                       │    │
│              └──────────────────────────────────────────┘    │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

### 2.3 步骤 2：帮教信息

```
┌──────────────────────────────────────────────────────────────┐
│  ▍帮教信息                                                    │
│                                                              │
│  帮教类别 *  ┌──────────────────┐  当前状态   ┌──────────┐  │
│              │ 刑满释放     ▼   │             │ 正常   ▼ │  │
│              └──────────────────┘             └──────────┘  │
│                                                              │
│  帮教起始 *  ┌──────────────────┐  帮教期限 * ┌──────────┐  │
│              │ YYYY-MM-DD  📅   │             │ YYYY-MM-DD│  │
│              └──────────────────┘             └──────────┘  │
│                                                              │
│  所属司法所 *┌──────────────────┐  责任人     ┌──────────┐  │
│              │ XX司法所     ▼   │             │ 选择人员 ▼│  │
│              └──────────────────┘             └──────────┘  │
│                                                              │
│  犯罪类型    ┌──────────────────┐  刑    期   ┌──────────┐  │
│              │ 请输入犯罪类型    │             │ 3年       │  │
│              └──────────────────┘             └──────────┘  │
│                                                              │
│  原判刑罚    ┌──────────────────┐  释放日期   ┌──────────┐  │
│              │ 有期徒刑     ▼   │             │ YYYY-MM-DD│  │
│              └──────────────────┘             └──────────┘  │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

### 2.4 步骤 3：家庭信息

```
┌──────────────────────────────────────────────────────────────┐
│  ▍家庭信息                                                    │
│                                                              │
│  婚姻状况    ┌──────────────────┐  家庭人口   ┌──────────┐  │
│              │ 已婚          ▼  │             │ 3         │  │
│              └──────────────────┘             └──────────┘  │
│                                                              │
│  家庭经济    ┌──────────────────┐  是否低保   ┌──────────┐  │
│              │ 一般          ▼  │             │ 是 / 否   │  │
│              └──────────────────┘             └──────────┘  │
│                                                              │
│  ▍紧急联系人                                                  │
│                                                              │
│  联系人姓名  ┌──────────────────┐  关    系   ┌──────────┐  │
│              │ 请输入姓名        │             │ 父亲   ▼  │  │
│              └──────────────────┘             └──────────┘  │
│                                                              │
│  联系电话    ┌──────────────────────────────────────┐        │
│              │ 请输入手机号                          │        │
│              └──────────────────────────────────────┘        │
│                                                              │
│  备    注    ┌──────────────────────────────────────┐        │
│              │                                      │        │
│              │ 其他需要说明的情况                    │        │
│              │                                      │        │
│              └──────────────────────────────────────┘        │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## 3. 字段校验规则

### 3.1 完整字段定义

#### 步骤 1：基本信息

| 字段 | 字段名 | 必填 | 类型 | 校验规则 | 错误提示 |
|------|--------|------|------|----------|----------|
| 身份证号 | `idCard` | ✅ | string | 18位，最后一位可为X；`/^\d{17}[\dX]$/` | "请输入有效的18位身份证号" |
| 姓名 | `name` | ✅ | string | 2-20个字符，不允许数字和特殊字符 | "请输入2-20位中文姓名" |
| 性别 | `gender` | ✅ | enum | `male` / `female`，从身份证自动推算 | "请选择性别" |
| 出生日期 | `birthDate` | ✅ | date | 从身份证自动推算，YYYY-MM-DD | "请选择出生日期" |
| 民族 | `ethnicity` | ✅ | string | 从枚举列表选择 | "请选择民族" |
| 文化程度 | `education` | ❌ | enum | 小学/初中/高中/大专/本科/硕士/博士 | — |
| 联系电话 | `phone` | ❌ | string | `/^1[3-9]\d{9}$/` | "请输入有效的手机号" |
| 户籍地址 | `registeredAddress` | ✅ | string | 5-200个字符 | "请输入户籍地址" |
| 现住地址 | `currentAddress` | ✅ | string | 5-200个字符 | "请输入现住地址" |

#### 步骤 2：帮教信息

| 字段 | 字段名 | 必填 | 类型 | 校验规则 | 错误提示 |
|------|--------|------|------|----------|----------|
| 帮教类别 | `category` | ✅ | enum | `released_prisoner` / `community_correction` / `other` | "请选择帮教类别" |
| 当前状态 | `status` | ❌ | enum | 默认 `normal`，可选 | — |
| 帮教起始 | `startDate` | ✅ | date | 不晚于今天 | "请选择帮教起始日期" |
| 帮教期限 | `endDate` | ✅ | date | 必须晚于帮教起始 | "帮教期限必须晚于起始日期" |
| 所属司法所 | `departmentId` | ✅ | number | 从接口获取列表 | "请选择所属司法所" |
| 责任人 | `responsiblePersonId` | ❌ | number | 根据司法所联动筛选 | — |
| 犯罪类型 | `crimeType` | ❌ | string | 0-100字符 | — |
| 刑期 | `sentence` | ❌ | string | 0-50字符 | — |
| 原判刑罚 | `originalSentence` | ❌ | enum | 有期徒刑/无期徒刑/拘役/管制/其他 | — |
| 释放日期 | `releaseDate` | ❌ | date | 不晚于今天 | "释放日期不能晚于今天" |

#### 步骤 3：家庭信息

| 字段 | 字段名 | 必填 | 类型 | 校验规则 | 错误提示 |
|------|--------|------|------|----------|----------|
| 婚姻状况 | `maritalStatus` | ❌ | enum | `single` / `married` / `divorced` / `widowed` | — |
| 家庭人口 | `familyCount` | ❌ | number | 1-20的整数 | "请输入1-20的整数" |
| 家庭经济 | `economicStatus` | ❌ | enum | `poor` / `general` / `good` | — |
| 是否低保 | `isSubsistence` | ❌ | boolean | 默认 false | — |
| 紧急联系人 | `emergencyContact` | ❌ | string | 2-20字符 | — |
| 关系 | `emergencyRelation` | ❌ | enum | 父亲/母亲/配偶/子女/兄弟/姐妹/其他 | — |
| 联系电话 | `emergencyPhone` | ❌ | string | `/^1[3-9]\d{9}$/` | "请输入有效的手机号" |
| 备注 | `remark` | ❌ | string | 0-500字符 | — |

---

## 4. 联动逻辑

### 4.1 身份证号 → 性别 + 出生日期

```typescript
function parseIdCard(idCard: string) {
  if (!/^\d{17}[\dX]$/.test(idCard)) return null;

  // 出生日期：第7-14位
  const year = idCard.substring(6, 10);
  const month = idCard.substring(10, 12);
  const day = idCard.substring(12, 14);
  const birthDate = `${year}-${month}-${day}`;

  // 性别：第17位，奇数为男，偶数为女
  const genderCode = parseInt(idCard.charAt(16));
  const gender = genderCode % 2 === 1 ? 'male' : 'female';

  return { birthDate, gender };
}
```

**触发时机**：身份证号输入框 `blur` 事件（非 `input`，避免频繁触发）

**行为**：
1. 校验身份证格式
2. 调用 `parseIdCard` 提取信息
3. 自动填充性别（`el-radio` 选中）和出生日期（`el-date-picker` 值）
4. 如果字段已有值，弹出确认框："是否用身份证信息覆盖当前填写的性别和出生日期？"
5. 显示提示："已根据身份证号自动填充性别和出生日期"

### 4.2 司法所 → 责任人

```typescript
// 当司法所选择变化时
watch(() => form.departmentId, async (newDeptId) => {
  if (newDeptId) {
    // 请求该司法所下的工作人员列表
    const staff = await getStaffByDepartment(newDeptId);
    responsiblePersonOptions.value = staff;
    // 清空已选责任人（如果不在新列表中）
    if (!staff.find(s => s.id === form.responsiblePersonId)) {
      form.responsiblePersonId = undefined;
    }
  } else {
    responsiblePersonOptions.value = [];
    form.responsiblePersonId = undefined;
  }
});
```

### 4.3 现住地址 = 户籍地址

```typescript
// 复选框"同户籍地址"
watch(() => sameAsRegistered, (checked) => {
  if (checked) {
    form.currentAddress = form.registeredAddress;
  }
});

// 户籍地址变化时，如果勾选了同步，也更新现住地址
watch(() => form.registeredAddress, (newAddr) => {
  if (sameAsRegistered.value) {
    form.currentAddress = newAddr;
  }
});
```

### 4.4 帮教期限校验

```typescript
// 帮教起始变化时，校验期限
watch(() => form.startDate, (newStart) => {
  if (form.endDate && newStart && new Date(newStart) >= new Date(form.endDate)) {
    form.endDate = ''; // 清空期限
    ElMessage.warning('帮教期限已重置，请重新选择');
  }
});
```

---

## 5. 表单数据结构

### 5.1 完整表单 Model

```typescript
interface PersonFormModel {
  // 步骤 1
  idCard: string;
  name: string;
  gender: 'male' | 'female' | '';
  birthDate: string;
  ethnicity: string;
  education: string;
  phone: string;
  registeredAddress: string;
  currentAddress: string;

  // 步骤 2
  category: 'released_prisoner' | 'community_correction' | 'other' | '';
  status: 'normal' | 'warning' | 'abnormal' | 'released';
  startDate: string;
  endDate: string;
  departmentId: number | undefined;
  responsiblePersonId: number | undefined;
  crimeType: string;
  sentence: string;
  originalSentence: string;
  releaseDate: string;

  // 步骤 3
  maritalStatus: 'single' | 'married' | 'divorced' | 'widowed' | '';
  familyCount: number | undefined;
  economicStatus: 'poor' | 'general' | 'good' | '';
  isSubsistence: boolean;
  emergencyContact: string;
  emergencyRelation: string;
  emergencyPhone: string;
  remark: string;
}
```

### 5.2 表单默认值

```typescript
const defaultForm: PersonFormModel = {
  idCard: '', name: '', gender: '', birthDate: '',
  ethnicity: '汉族', education: '', phone: '',
  registeredAddress: '', currentAddress: '',

  category: '', status: 'normal', startDate: '', endDate: '',
  departmentId: undefined, responsiblePersonId: undefined,
  crimeType: '', sentence: '', originalSentence: '', releaseDate: '',

  maritalStatus: '', familyCount: undefined,
  economicStatus: '', isSubsistence: false,
  emergencyContact: '', emergencyRelation: '', emergencyPhone: '',
  remark: '',
};
```

---

## 6. 提交/保存草稿逻辑

### 6.1 流程图

```
用户填写表单
  │
  ├── 点击"下一步"
  │     ├── 当前步骤校验通过 → 切换到下一步
  │     └── 校验失败 → 高亮第一个错误字段，滚动到该字段
  │
  ├── 点击"上一步"
  │     └── 直接切换，不校验
  │
  ├── 点击"保存草稿"
  │     └── 将当前 formModel 存入 localStorage
  │         key: `draft_person_${userId}` 或 `draft_person_new`
  │         显示"草稿已保存"提示
  │
  └── 点击"提交"（最后一步）
        ├── 全量校验（三步所有字段）
        │   ├── 校验通过 → 调用 POST/PUT 接口
        │   │   ├── 成功 → ElMessage.success → 关闭表单 → 刷新列表
        │   │   │         → 清除 localStorage 中的草稿
        │   │   └── 失败 → 显示后端返回的错误信息
        │   └── 校验失败 → 跳转到第一个错误字段所在步骤
        │                  → 高亮错误字段
        └── 提交中 → 按钮显示 loading，防止重复提交
```

### 6.2 草稿恢复

```
打开新增表单
  ├── 检查 localStorage 是否有草稿
  │   ├── 有草稿 → 弹窗提示"检测到未完成的草稿，是否恢复？"
  │   │   ├── 恢复 → 填充表单，跳转到草稿记录的步骤
  │   │   └── 不恢复 → 清除草稿，使用默认值
  │   └── 无草稿 → 使用默认值
  └── 编辑模式 → 不检查草稿，直接加载接口数据
```

### 6.3 草稿存储结构

```typescript
interface DraftData {
  form: PersonFormModel;
  currentStep: number;        // 当前步骤（0/1/2）
  savedAt: string;            // ISO 8601
  personId?: number;          // 编辑模式时有值
}
```

存储 key：
- 新增：`draft_person_new`
- 编辑：`draft_person_edit_${personId}`

---

## 7. 接口需求

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 新增人员 | POST | `/api/persons` | 创建人员记录 |
| 更新人员 | PUT | `/api/persons/:id` | 更新人员记录 |
| 校验身份证唯一 | GET | `/api/persons/check-idcard?idCard=xxx` | 检查是否已存在 |
| 获取民族列表 | GET | `/api/enums/ethnicities` | 民族下拉选项 |
| 获取司法所列表 | GET | `/api/departments` | 司法所下拉选项 |
| 获取司法所人员 | GET | `/api/departments/:id/staff` | 责任人下拉选项 |

### 7.1 新增接口详细

```
POST /api/persons
Content-Type: application/json
Authorization: Bearer <token>

Request Body: PersonFormModel (所有字段)

Response 200:
{
  "code": 0,
  "message": "创建成功",
  "data": {
    "id": 123
  }
}

Response 400 (校验失败):
{
  "code": 40001,
  "message": "身份证号已存在",
  "data": null,
  "errors": {
    "idCard": "该身份证号已登记，人员姓名：张三"
  }
}
```

### 7.2 更新接口详细

```
PUT /api/persons/123
Content-Type: application/json
Authorization: Bearer <token>

Request Body: PersonFormModel

Response 200:
{
  "code": 0,
  "message": "更新成功",
  "data": null
}
```

---

## 8. 验收标准

| 编号 | 标准 |
|------|------|
| AC-1 | 步骤条正确显示当前步骤，可点击已完成步骤回退 |
| AC-2 | 输入身份证号后自动填充性别和出生日期 |
| AC-3 | 必填字段为空时，点击下一步显示校验错误 |
| AC-4 | 所有校验规则正确执行（身份证格式、手机号格式、日期逻辑等） |
| AC-5 | 保存草稿后刷新页面，打开表单可恢复 |
| AC-6 | 提交成功后关闭表单，列表自动刷新 |
| AC-7 | 提交失败显示后端错误信息 |
| AC-8 | 提交中按钮 loading，防止重复提交 |
| AC-9 | 编辑模式正确回填所有字段 |
| AC-10 | 身份证号已存在时显示唯一性错误 |
| AC-11 | 司法所切换后责任人列表联动更新 |
| AC-12 | 勾选"同户籍地址"后现住地址同步 |
| AC-13 | 帮教期限早于起始日期时阻止提交 |
| AC-14 | 500 字符以上的备注字段截断提示 |

---

## 9. 测试用例清单

### 9.1 单元测试（Vitest）

| TC | 描述 | 预期 |
|----|------|------|
| UT-PF-01 | `parseIdCard('330102199001011234')` | `{ birthDate: '1990-01-01', gender: 'male' }` |
| UT-PF-02 | `parseIdCard('330102199001011235')` (偶数位) | `{ gender: 'female' }` |
| UT-PF-03 | `parseIdCard('12345')` (格式错误) | `null` |
| UT-PF-04 | 身份证校验函数：有效身份证 | 返回 `true` |
| UT-PF-05 | 身份证校验函数：无效校验位 | 返回 `false` |
| UT-PF-06 | 手机号校验：`13812341234` | 返回 `true` |
| UT-PF-07 | 手机号校验：`12345678901` | 返回 `false` |
| UT-PF-08 | 日期校验：endDate < startDate | 返回错误 |
| UT-PF-09 | 草稿保存/读取 | localStorage 正确存取 |
| UT-PF-10 | 草稿恢复 | 表单数据正确填充 |

### 9.2 E2E 测试（Playwright）

| TC | 描述 | 预期 |
|----|------|------|
| E2E-PF-01 | 打开新增表单 | 步骤 1 显示，步骤条正确 |
| E2E-PF-02 | 输入身份证号后 blur | 性别和出生日期自动填充 |
| E2E-PF-03 | 步骤 1 必填为空点下一步 | 显示校验错误 |
| E2E-PF-04 | 步骤 1 校验通过点下一步 | 切换到步骤 2 |
| E2E-PF-05 | 步骤 2 点上一步 | 回到步骤 1，数据保留 |
| E2E-PF-06 | 保存草稿后刷新页面 | 提示恢复草稿 |
| E2E-PF-07 | 完整填写后提交 | 成功提示，表单关闭 |
| E2E-PF-08 | 编辑模式打开表单 | 所有字段正确回填 |
| E2E-PF-09 | 输入已存在的身份证号提交 | 显示"身份证号已存在"错误 |
| E2E-PF-10 | 司法所切换 | 责任人下拉选项变化 |
| E2E-PF-11 | 勾选"同户籍地址" | 现住地址同步 |
| E2E-PF-12 | 帮教期限设为早于起始日期 | 校验错误 |
| E2E-PF-13 | 提交中再次点击提交 | 按钮 loading，不重复请求 |
| E2E-PF-14 | 帮教期限早于起始日期提交 | 跳转到步骤 2，高亮错误字段 |
