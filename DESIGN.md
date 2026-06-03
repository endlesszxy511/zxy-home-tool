# zxy-home-tool 技术选型与功能设计文档

> 版本：v1.0  
> 日期：2026-06-03  
> 作者：zxy

---

## 目录

1. [项目概述与选型理由](#第一章项目概述与选型理由)
2. [功能模块设计](#第二章功能模块设计)
3. [项目目录结构](#第三章项目目录结构)
4. [数据库设计](#第四章数据库设计)
5. [API 接口设计](#第五章api-接口设计)
6. [前端页面设计](#第六章前端页面设计)
7. [核心依赖清单](#第七章核心依赖清单)
8. [Docker 部署方案](#第八章docker-部署方案)
9. [跨机器部署方案](#第九章跨机器部署方案)
10. [扩展性设计](#第十章扩展性设计)

---

## 第一章：项目概述与选型理由

### 1.1 项目目标

构建一个面向个人/家庭使用的全栈 Web 工具平台，首个核心功能为**家庭收支管理**，支持：

- 多成员收支记录（增删改查）
- 灵活分类体系（收入/支出双分类树）
- 月度预算管理
- 数据报表与可视化图表（仪表盘、分类分析、趋势分析、预算对比、成员分析）
- 数据导出（Excel）
- 未来可扩展更多家庭功能（家务分配、家庭库存、日程管理等）

### 1.2 使用场景

| 场景 | 说明 |
|------|------|
| 日常记账 | 随时记录家庭日常收支，按分类和成员归档 |
| 月度复盘 | 月末查看本月收支汇总、分类占比、趋势变化 |
| 预算控制 | 为各支出分类设置月度预算，实时监控使用率 |
| 年度分析 | 查看全年 12 个月的收支趋势和储蓄率 |
| 成员分析 | 对比各家庭成员的消费情况 |
| 数据导出 | 导出 Excel 进行离线分析或存档 |

### 1.3 技术选型对比

| 维度 | Java Spring Boot | Python FastAPI | Node.js (Next.js) | Go (Gin) |
|------|-----------------|----------------|-------------------|----------|
| 开发速度 | ★★★ | ★★★★★ | ★★★★ | ★★★ |
| 数据分析生态 | ★★★ | ★★★★★ | ★★★ | ★★ |
| 报表/图表能力 | ★★★ | ★★★★ | ★★★★ | ★★ |
| Docker 镜像大小 | ~400MB | ~100MB | ~150MB | ~30MB |
| 部署复杂度 | 中 | 低 | 低 | 最低 |
| 社区/生态 | ★★★★★ | ★★★★ | ★★★★★ | ★★★ |
| SQLite 集成 | ★★★★ | ★★★★★ | ★★★★ | ★★★★ |

### 1.4 最终技术选型

| 层级 | 技术 | 版本 | 选型理由 |
|------|------|------|---------|
| **后端框架** | Python FastAPI | >= 0.115 | 开发速度快、数据分析生态强、异步支持好 |
| **前端框架** | Vue 3 | ^3.5 | 上手简单、中文友好、Composition API 灵活 |
| **UI 组件库** | Element Plus | ^2.14 | 组件丰富、文档完善、国内社区活跃 |
| **图表库** | Apache ECharts | ^6.1 | 图表类型丰富、交互强大、中文文档完善 |
| **图表封装** | vue-echarts | ^8.0 | Vue3 官方推荐的 ECharts 封装 |
| **数据库** | SQLite | 3.x | 嵌入式、零配置、单文件易备份迁移 |
| **ORM** | SQLAlchemy 2.0 | >= 2.0 | 功能强大、支持异步、方言抽象便于迁移 |
| **数据库迁移** | Alembic | >= 1.14 | SQLAlchemy 官方迁移工具 |
| **部署** | Docker + Docker Compose | 最新 | 一键部署、环境一致性、易迁移 |
| **Web 服务器** | Nginx | Alpine | 前端静态资源服务 + API 反向代理 |
| **构建工具** | Vite | ^8.0 | 极速 HMR、开箱即用 |
| **状态管理** | Pinia | ^3.0 | Vue3 官方推荐、TypeScript 友好 |

### 1.5 架构概览

```
┌─────────────────────────────────────────────────┐
│                   Browser                       │
│  ┌───────────────────────────────────────────┐  │
│  │  Vue3 + Element Plus + ECharts            │  │
│  │  (Vite build → static files)              │  │
│  └──────────────┬────────────────────────────┘  │
│                 │ /api/*                        │
├─────────────────┼───────────────────────────────┤
│  Nginx          │                               │
│  (port 80)      │                               │
│  ├── /  → 静态资源                               │
│  └── /api/ → proxy_pass                         │
└─────────────────┼───────────────────────────────┘
                  │
┌─────────────────┼───────────────────────────────┐
│  FastAPI        │                               │
│  (port 8000)    │                               │
│  ├── /api/v1/members                            │
│  ├── /api/v1/categories                         │
│  ├── /api/v1/transactions                       │
│  ├── /api/v1/budgets                            │
│  └── /api/v1/reports                            │
│                 │                               │
│  ┌──────────────▼────────────┐                  │
│  │  SQLAlchemy + aiosqlite   │                  │
│  │  SQLite (home_tool.db)    │                  │
│  └───────────────────────────┘                  │
└─────────────────────────────────────────────────┘
```

---

## 第二章：功能模块设计

### 2.1 收支记录管理（Transactions）

核心功能，记录每一笔家庭的收入和支出。

**字段设计：**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| 类型 | 枚举(income/expense) | 是 | 收入或支出 |
| 金额 | DECIMAL(12,2) | 是 | 正数，精度到分 |
| 分类 | 外键→categories | 是 | 选择对应的收入/支出分类 |
| 成员 | 外键→family_members | 否 | 记录是哪个成员的收支 |
| 日期 | DATE | 是 | 收支发生的日期 |
| 备注 | VARCHAR(500) | 否 | 自由文本描述 |

**功能特性：**
- 新增/编辑/删除收支记录
- 列表展示支持分页（默认每页 20 条）
- 多维度筛选：日期范围、收支类型、分类、成员、关键词搜索
- 支持按筛选条件导出 Excel 文件
- 按日期倒序排列（最新的在前面）

### 2.2 分类管理（Categories）

管理收入和支出的分类体系。

**分类体系：**
- 分为"收入分类"和"支出分类"两套，互不干扰
- 每个分类可设置图标（Emoji 或 Element Plus 图标名）和颜色
- 支持软删除（停用），已有交易的分类停用后仍保留在历史记录中

**预置默认分类：**

| 类型 | 分类名称 | 图标 | 颜色 |
|------|---------|------|------|
| 支出 | 餐饮 | 🍜 | #FF6384 |
| 支出 | 交通 | 🚗 | #FF9F40 |
| 支出 | 住房 | 🏠 | #FFCE56 |
| 支出 | 水电燃气 | 💡 | #4BC0C0 |
| 支出 | 购物 | 🛒 | #36A2EB |
| 支出 | 娱乐 | 🎮 | #9966FF |
| 支出 | 医疗 | 🏥 | #FF6384 |
| 支出 | 教育 | 📚 | #C9CBCF |
| 支出 | 通讯 | 📱 | #4DC9F6 |
| 支出 | 其他支出 | 📦 | #909399 |
| 收入 | 工资 | 💰 | #67C23A |
| 收入 | 奖金 | 🎁 | #E6A23C |
| 收入 | 投资收益 | 📈 | #409EFF |
| 收入 | 兼职 | 💼 | #F56C6C |
| 收入 | 其他收入 | 📥 | #909399 |

### 2.3 家庭成员管理（Members）

管理参与记账的家庭成员。

**功能特性：**
- 添加/编辑/停用家庭成员
- 每位成员设置：
  - **名称**：显示名称（如"爸爸"、"妈妈"）
  - **头像**：Emoji 图标标识
  - **颜色**：关联颜色，用于图表和表格中的视觉区分
- 收支记录中的"成员"字段为可选，支持不关联成员的记录

### 2.4 预算管理（Budgets）

按月为各支出分类设置预算额度。

**功能特性：**
- 选择年月，查看/设置该月的分类预算
- 每个支出分类每月只能设置一个预算金额
- 支持批量设置（一次性设置所有分类的预算）
- 实时显示预算使用情况：
  - 已花费金额
  - 剩余金额
  - 使用率百分比
  - 进度条（绿色 <60%、黄色 60%-80%、红色 >80%）
- 超支预警提示

### 2.5 数据报表与图表

#### 2.5.1 仪表盘（Dashboard）— 首页

首页一屏展示本月核心财务信息：

| 区域 | 内容 | 交互 |
|------|------|------|
| 顶部 | 3 张汇总卡片：本月总收入、本月总支出、本月结余 | 月份切换器可切换查看月份 |
| 中部左 | 分类支出饼图（ECharts Pie） | 悬浮显示金额和占比 |
| 中部右 | 日支出趋势折线图（ECharts Line） | 悬浮显示每日金额 |
| 底部 | 最近 10 条收支记录（精简表格） | 点击跳转详情 |

#### 2.5.2 报表页面（Reports）

深度分析页面，通过 Tab 切换不同维度的报表：

| Tab | 图表类型 | 数据内容 |
|-----|---------|---------|
| 年度汇总 | 表格 | 12 行数据：每月收入、支出、结余 |
| 分类分析 | 饼图 + 表格 | 各分类金额及占比，点击可下钻 |
| 趋势分析 | 折线图 | 按日/月维度的收支趋势，可切换粒度 |
| 预算对比 | 柱状图 | 各分类的预算金额 vs 实际花费 |
| 成员分析 | 饼图 + 表格 | 各成员的收支金额及占比 |

所有报表支持：
- 年份/月份选择器（默认当前月）
- 收支类型筛选（默认支出）

### 2.6 数据导出

- 后端使用 `openpyxl` 生成 `.xlsx` 文件
- 导出范围跟随当前筛选条件（日期范围、分类、成员等）
- Excel 表头：日期、类型、分类、金额、成员、备注
- 文件通过 HTTP Response 下载，Content-Type 为 `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`

---

## 第三章：项目目录结构

```
zxy-home-tool/
├── DESIGN.md                          # 本设计文档
├── docker-compose.yml                 # Docker 编排
├── .env.example                       # 环境变量模板
├── .gitignore                         # Git 忽略规则
│
├── backend/                           # 后端服务
│   ├── Dockerfile                     # 后端镜像定义
│   ├── requirements.txt               # Python 依赖
│   ├── alembic.ini                    # Alembic 配置
│   ├── alembic/                       # 数据库迁移
│   │   ├── env.py
│   │   └── versions/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI 入口，CORS、lifespan
│   │   ├── config.py                  # Pydantic Settings 配置
│   │   ├── database.py                # SQLAlchemy 引擎、会话工厂
│   │   ├── dependencies.py            # 共享依赖（get_db 等）
│   │   │
│   │   ├── models/                    # SQLAlchemy ORM 模型
│   │   │   ├── __init__.py
│   │   │   ├── base.py                # 公共基类（id, created_at, updated_at）
│   │   │   ├── member.py              # FamilyMember 模型
│   │   │   ├── category.py            # Category 模型
│   │   │   ├── transaction.py         # Transaction 模型
│   │   │   └── budget.py              # Budget 模型
│   │   │
│   │   ├── schemas/                   # Pydantic 请求/响应模型
│   │   │   ├── __init__.py
│   │   │   ├── common.py              # 分页、统一响应封装
│   │   │   ├── member.py
│   │   │   ├── category.py
│   │   │   ├── transaction.py
│   │   │   ├── budget.py
│   │   │   └── report.py              # 报表响应模型
│   │   │
│   │   ├── api/                       # 路由处理器
│   │   │   ├── __init__.py
│   │   │   ├── router.py              # 顶层路由聚合
│   │   │   ├── members.py             # /api/v1/members
│   │   │   ├── categories.py          # /api/v1/categories
│   │   │   ├── transactions.py        # /api/v1/transactions
│   │   │   ├── budgets.py             # /api/v1/budgets
│   │   │   └── reports.py             # /api/v1/reports
│   │   │
│   │   ├── services/                  # 业务逻辑层
│   │   │   ├── __init__.py
│   │   │   ├── member_service.py
│   │   │   ├── category_service.py
│   │   │   ├── transaction_service.py
│   │   │   ├── budget_service.py
│   │   │   ├── report_service.py      # 报表聚合查询
│   │   │   └── export_service.py      # Excel 导出
│   │   │
│   │   └── core/
│   │       ├── __init__.py
│   │       ├── exceptions.py          # 自定义异常 + 处理器
│   │       └── seed.py                # 默认数据初始化
│   │
│   ├── data/                          # SQLite 数据文件（gitignore）
│   │   └── .gitkeep
│   └── tests/                         # 测试
│       ├── __init__.py
│       ├── conftest.py
│       ├── test_members.py
│       ├── test_categories.py
│       ├── test_transactions.py
│       ├── test_budgets.py
│       └── test_reports.py
│
└── frontend/                          # 前端应用
    ├── Dockerfile                     # 前端镜像（多阶段构建）
    ├── nginx.conf                     # Nginx 配置
    ├── index.html
    ├── package.json
    ├── vite.config.ts                 # Vite 配置（API 代理、Element Plus 自动导入）
    ├── tsconfig.json
    ├── env.d.ts
    ├── .env.development               # VITE_API_BASE_URL=http://localhost:8000
    ├── .env.production                # VITE_API_BASE_URL=/api
    ├── public/
    │   └── favicon.ico
    └── src/
        ├── main.ts                    # 应用入口，注册插件
        ├── App.vue                    # 根组件
        ├── router/
        │   └── index.ts               # Vue Router 路由配置
        ├── stores/                    # Pinia 状态管理
        │   ├── member.ts
        │   ├── category.ts
        │   ├── transaction.ts
        │   └── budget.ts
        ├── api/                       # Axios API 客户端
        │   ├── request.ts             # Axios 实例 + 拦截器
        │   ├── members.ts
        │   ├── categories.ts
        │   ├── transactions.ts
        │   ├── budgets.ts
        │   └── reports.ts
        ├── views/                     # 页面级组件
        │   ├── Dashboard.vue          # 仪表盘首页
        │   ├── Transactions.vue       # 收支记录
        │   ├── Reports.vue            # 数据报表
        │   ├── Budgets.vue            # 预算管理
        │   ├── Members.vue            # 成员管理
        │   └── Categories.vue         # 分类管理
        ├── components/                # 可复用组件
        │   ├── layout/
        │   │   ├── AppLayout.vue      # 整体布局（侧边栏+头部+内容区）
        │   │   ├── Sidebar.vue        # 侧边导航
        │   │   └── AppHeader.vue      # 顶部栏
        │   ├── transaction/
        │   │   ├── TransactionTable.vue   # 收支记录表格
        │   │   ├── TransactionForm.vue    # 新增/编辑弹窗
        │   │   └── TransactionFilter.vue  # 筛选栏
        │   ├── charts/
        │   │   ├── CategoryPieChart.vue   # 分类饼图
        │   │   ├── TrendLineChart.vue     # 趋势折线图
        │   │   ├── BudgetBarChart.vue     # 预算对比柱状图
        │   │   └── MonthlySummaryCard.vue # 月度汇总卡片
        │   └── common/
        │       ├── ConfirmDialog.vue      # 确认弹窗
        │       └── ExportButton.vue       # 导出按钮
        ├── composables/               # Vue3 组合式函数
        │   ├── usePagination.ts       # 分页逻辑
        │   └── useDateRange.ts        # 日期范围逻辑
        ├── utils/
        │   ├── format.ts              # 金额/日期格式化
        │   └── constants.ts           # 枚举、常量
        └── styles/
            └── global.scss            # 全局样式
```

---

## 第四章：数据库设计

### 4.1 公共基类

所有表继承自公共基类，包含以下字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键，自增 |
| created_at | DATETIME | 创建时间，自动设置 |
| updated_at | DATETIME | 更新时间，自动更新 |

### 4.2 family_members 表（家庭成员）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 主键 |
| name | VARCHAR(50) | NOT NULL, UNIQUE | 成员名称 |
| avatar | VARCHAR(10) | DEFAULT '' | Emoji 头像标识 |
| color | VARCHAR(7) | DEFAULT '#409EFF' | 十六进制颜色值 |
| is_active | BOOLEAN | DEFAULT TRUE | 是否启用（软删除） |
| sort_order | INTEGER | DEFAULT 0 | 排序权重 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

### 4.3 categories 表（收支分类）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 主键 |
| name | VARCHAR(50) | NOT NULL | 分类名称 |
| type | VARCHAR(10) | NOT NULL | 分类类型：'income' 或 'expense' |
| icon | VARCHAR(50) | DEFAULT '' | 图标（Emoji 或图标名） |
| color | VARCHAR(7) | DEFAULT '#909399' | 十六进制颜色值 |
| is_active | BOOLEAN | DEFAULT TRUE | 是否启用（软删除） |
| sort_order | INTEGER | DEFAULT 0 | 排序权重 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

**约束：** `UNIQUE(name, type)` — 同类型下名称唯一，但收入和支出可以有相同名称的分类。

### 4.4 transactions 表（收支记录）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 主键 |
| type | VARCHAR(10) | NOT NULL | 'income' 或 'expense' |
| amount | DECIMAL(12,2) | NOT NULL | 金额（始终为正数） |
| category_id | INTEGER | FK → categories.id, NOT NULL | 分类外键 |
| member_id | INTEGER | FK → family_members.id, NULLABLE | 成员外键（可选） |
| date | DATE | NOT NULL | 收支日期 |
| note | VARCHAR(500) | DEFAULT '' | 备注说明 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

**索引：**

| 索引名 | 字段 | 类型 | 说明 |
|--------|------|------|------|
| idx_transactions_date | date | 普通 | 按日期查询 |
| idx_transactions_type_date | (type, date) | 复合 | 按类型+日期筛选 |
| idx_transactions_category_id | category_id | 普通 | 按分类查询 |
| idx_transactions_member_id | member_id | 普通 | 按成员查询 |

### 4.5 budgets 表（月度预算）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 主键 |
| category_id | INTEGER | FK → categories.id, NOT NULL | 分类外键 |
| amount | DECIMAL(12,2) | NOT NULL | 月度预算金额 |
| year | INTEGER | NOT NULL | 年份（如 2026） |
| month | INTEGER | NOT NULL | 月份（1-12） |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

**约束：** `UNIQUE(category_id, year, month)` — 每个分类每月只能有一条预算记录。

### 4.6 ER 关系图

```
┌──────────────────┐         ┌──────────────────┐         ┌──────────────────┐
│  family_members  │         │  transactions    │         │   categories     │
├──────────────────┤         ├──────────────────┤         ├──────────────────┤
│ id (PK)          │◄──┐     │ id (PK)          │     ┌──►│ id (PK)          │
│ name             │   │     │ type             │     │   │ name             │
│ avatar           │   │     │ amount           │     │   │ type             │
│ color            │   └─────│ member_id (FK)   │     │   │ icon             │
│ is_active        │         │ category_id (FK) │─────┘   │ color            │
│ sort_order       │         │ date             │         │ is_active        │
│ created_at       │         │ note             │         │ sort_order       │
│ updated_at       │         │ created_at       │         │ created_at       │
└──────────────────┘         │ updated_at       │         │ updated_at       │
                             └──────────────────┘         └────────┬─────────┘
                                    ▲                              │
                                    │                              │
                             ┌──────┴─────────────┐               │
                             │      budgets       │               │
                             ├────────────────────┤               │
                             │ id (PK)            │               │
                             │ category_id (FK)   │───────────────┘
                             │ amount             │
                             │ year               │
                             │ month              │
                             │ created_at         │
                             │ updated_at         │
                             └────────────────────┘
```

**关系说明：**
- `family_members` 1 ← * `transactions`：一个成员可以有多条收支记录（member_id 可为空）
- `categories` 1 ← * `transactions`：一个分类可以有多条收支记录
- `categories` 1 ← * `budgets`：一个分类可以有多条预算记录（每月一条）

---

## 第五章：API 接口设计

### 5.1 通用规范

**Base URL:** `/api/v1`

**统一响应格式：**

```json
{
  "code": 0,
  "message": "ok",
  "data": { ... }
}
```

**分页列表响应：**

```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "items": [...],
    "total": 42,
    "page": 1,
    "page_size": 20
  }
}
```

**错误响应：**

```json
{
  "code": 400,
  "message": "分类名称已存在",
  "data": null
}
```

### 5.2 家庭成员接口（/api/v1/members）

| 方法 | 路径 | 说明 | 参数 |
|------|------|------|------|
| GET | /members | 获取成员列表 | `?include_inactive=true` |
| GET | /members/{id} | 获取单个成员 | - |
| POST | /members | 创建成员 | Body: `{name, avatar?, color?, sort_order?}` |
| PUT | /members/{id} | 更新成员 | Body: `{name?, avatar?, color?, sort_order?}` |
| DELETE | /members/{id} | 停用成员（软删除） | - |

### 5.3 分类接口（/api/v1/categories）

| 方法 | 路径 | 说明 | 参数 |
|------|------|------|------|
| GET | /categories | 获取分类列表 | `?type=income\|expense&include_inactive=true` |
| GET | /categories/{id} | 获取单个分类 | - |
| POST | /categories | 创建分类 | Body: `{name, type, icon?, color?, sort_order?}` |
| PUT | /categories/{id} | 更新分类 | Body: `{name?, icon?, color?, sort_order?}` |
| DELETE | /categories/{id} | 停用分类（软删除） | - |

### 5.4 收支记录接口（/api/v1/transactions）

| 方法 | 路径 | 说明 | 参数 |
|------|------|------|------|
| GET | /transactions | 分页查询记录 | `?page=1&page_size=20&type=expense&category_id=1&member_id=2&start_date=2026-01-01&end_date=2026-01-31&keyword=午餐` |
| GET | /transactions/{id} | 获取单条记录 | - |
| POST | /transactions | 创建记录 | Body: `{type, amount, category_id, member_id?, date, note?}` |
| PUT | /transactions/{id} | 更新记录 | Body: `{type?, amount?, category_id?, member_id?, date?, note?}` |
| DELETE | /transactions/{id} | 删除记录（硬删除） | - |
| GET | /transactions/export | 导出 Excel | 同 GET 筛选参数，返回 `.xlsx` 文件流 |

**导出响应头：**
```
Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
Content-Disposition: attachment; filename="transactions_2026-01.xlsx"
```

### 5.5 预算接口（/api/v1/budgets）

| 方法 | 路径 | 说明 | 参数 |
|------|------|------|------|
| GET | /budgets | 获取预算列表 | `?year=2026&month=6` |
| GET | /budgets/{id} | 获取单条预算 | - |
| POST | /budgets | 创建预算 | Body: `{category_id, amount, year, month}` |
| PUT | /budgets/{id} | 更新预算金额 | Body: `{amount}` |
| DELETE | /budgets/{id} | 删除预算 | - |
| POST | /budgets/batch | 批量设置月度预算 | Body: `{year, month, items: [{category_id, amount}]}` |

### 5.6 报表接口（/api/v1/reports）

所有报表接口均为只读 GET 请求。

#### 5.6.1 GET /reports/summary — 收支汇总

**参数：** `?year=2026&month=6`（省略 month 则返回年度汇总）

**响应：**
```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "total_income": 15000.00,
    "total_expense": 8500.00,
    "balance": 6500.00,
    "period": "2026-06"
  }
}
```

**SQL 逻辑：** `SELECT type, SUM(amount) FROM transactions WHERE date BETWEEN start AND end GROUP BY type`

#### 5.6.2 GET /reports/category-breakdown — 分类分析

**参数：** `?type=expense&year=2026&month=6`

**响应：**
```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "items": [
      {
        "category_id": 1,
        "category_name": "餐饮",
        "color": "#FF6384",
        "amount": 2500.00,
        "percentage": 29.4
      }
    ]
  }
}
```

**SQL 逻辑：** `SELECT c.name, c.color, SUM(t.amount) FROM transactions t JOIN categories c ON t.category_id = c.id WHERE t.type = ? AND t.date BETWEEN ? AND ? GROUP BY t.category_id ORDER BY SUM(t.amount) DESC`

#### 5.6.3 GET /reports/trend — 趋势分析

**参数：** `?type=expense&year=2026&month=6&granularity=daily|monthly`

**响应：**
```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "labels": ["2026-06-01", "2026-06-02", "..."],
    "income": [100.00, 0, "..."],
    "expense": [50.00, 120.00, "..."]
  }
}
```

**SQL 逻辑：**
- daily: `SELECT date, type, SUM(amount) FROM transactions WHERE date BETWEEN ? AND ? GROUP BY date, type`
- monthly: `SELECT strftime('%Y-%m', date) as month, type, SUM(amount) FROM transactions WHERE strftime('%Y', date) = ? GROUP BY month, type`

#### 5.6.4 GET /reports/budget-comparison — 预算对比

**参数：** `?year=2026&month=6`

**响应：**
```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "items": [
      {
        "category_id": 1,
        "category_name": "餐饮",
        "color": "#FF6384",
        "budget": 3000.00,
        "actual": 2500.00,
        "remaining": 500.00,
        "usage_rate": 83.3
      }
    ]
  }
}
```

**SQL 逻辑：** `LEFT JOIN budgets b ON transactions.category_id = b.category_id AND b.year = ? AND b.month = ?`，然后按分类聚合实际支出。

#### 5.6.5 GET /reports/member-breakdown — 成员分析

**参数：** `?year=2026&month=6&type=expense`

**响应：**
```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "items": [
      {
        "member_id": 1,
        "member_name": "爸爸",
        "color": "#409EFF",
        "amount": 3000.00,
        "percentage": 35.3
      }
    ]
  }
}
```

---

## 第六章：前端页面设计

### 6.1 整体布局

采用 Element Plus 的 `el-container` 布局：

```
┌─────────────────────────────────────────────────┐
│  AppHeader（应用标题 + 当前日期）                  │
├──────────┬──────────────────────────────────────┤
│          │                                      │
│ Sidebar  │           <router-view>              │
│          │           (页面内容区)                  │
│ 📊 仪表盘 │                                      │
│ 📝 收支记录│                                      │
│ 📈 数据报表│                                      │
│ 💰 预算管理│                                      │
│ 👥 成员管理│                                      │
│ 📂 分类管理│                                      │
│          │                                      │
└──────────┴──────────────────────────────────────┘
```

- 侧边栏可折叠（`el-aside` 宽度 200px ↔ 64px）
- 导航菜单使用 `el-menu`，图标来自 `@element-plus/icons-vue`

### 6.2 Dashboard.vue（仪表盘首页）

```
┌──────────────────────────────────────────────────┐
│  [月份切换器: 2026年6月 ▼]                         │
├────────────┬────────────┬────────────────────────┤
│ 💰 总收入   │ 💸 总支出   │ 📊 结余                 │
│ ¥15,000    │ ¥8,500     │ ¥6,500                 │
│ ↑12% 环比  │ ↓5% 环比    │                         │
├────────────┴────────────┼────────────────────────┤
│  分类支出饼图             │  日支出趋势折线图        │
│  (ECharts Pie)          │  (ECharts Line)         │
│                         │                         │
├─────────────────────────┴────────────────────────┤
│  最近 10 条收支记录（精简 el-table）                 │
│  日期 | 分类 | 金额 | 成员 | 备注                    │
│  ...                                              │
└──────────────────────────────────────────────────┘
```

**组件拆分：**
- `MonthlySummaryCard.vue` × 3（收入/支出/结余卡片）
- `CategoryPieChart.vue`（分类饼图）
- `TrendLineChart.vue`（趋势折线图）
- 最近记录直接使用 `el-table`

### 6.3 Transactions.vue（收支记录）

```
┌──────────────────────────────────────────────────┐
│  [类型 ▼] [分类 ▼] [成员 ▼] [日期范围] [关键词] [搜索] [重置] │
│                                    [+ 新增记录] [导出 Excel] │
├──────────────────────────────────────────────────┤
│  el-table:                                       │
│  日期 | 类型 | 分类 | 金额 | 成员 | 备注 | 操作     │
│  2026-06-01 | 支出 | 🍜餐饮 | -¥50 | 爸爸 | 午餐 | 编辑 删除 │
│  2026-06-01 | 收入 | 💰工资 | +¥8000 | 妈妈 | 6月工资 | 编辑 删除 │
│  ...                                               │
├──────────────────────────────────────────────────┤
│  el-pagination: [上一页] 1 2 3 ... 10 [下一页]     │
└──────────────────────────────────────────────────┘
```

**弹窗（TransactionForm.vue）：**
```
┌─────────────────────────────┐
│  新增收支记录                 │
├─────────────────────────────┤
│  类型:  ( ) 收入  (●) 支出    │
│  金额:  [________]          │
│  分类:  [餐饮 ▼]             │
│  成员:  [爸爸 ▼] (可选)       │
│  日期:  [2026-06-01]         │
│  备注:  [________________]   │
│                             │
│         [取消]  [确定]       │
└─────────────────────────────┘
```

**交互：**
- 新增/编辑共用同一个 `el-dialog`
- 删除使用 `el-popconfirm` 二次确认
- 筛选条件变化自动触发查询

### 6.4 Reports.vue（数据报表）

```
┌──────────────────────────────────────────────────┐
│  [年度汇总] [分类分析] [趋势分析] [预算对比] [成员分析] │
│  年份: [2026 ▼]  月份: [6月 ▼]  类型: [支出 ▼]     │
├──────────────────────────────────────────────────┤
│                                                  │
│  根据当前 Tab 渲染对应图表                           │
│                                                  │
│  年度汇总 Tab:                                     │
│  el-table 12 行（月份 | 收入 | 支出 | 结余）          │
│                                                  │
│  分类分析 Tab:                                     │
│  ECharts 饼图 + 下方明细表格                         │
│                                                  │
│  趋势分析 Tab:                                     │
│  ECharts 折线图 + [日|月] 粒度切换                    │
│                                                  │
│  预算对比 Tab:                                     │
│  ECharts 分组柱状图（预算 vs 实际）                    │
│                                                  │
│  成员分析 Tab:                                     │
│  ECharts 饼图 + 下方明细表格                         │
│                                                  │
└──────────────────────────────────────────────────┘
```

### 6.5 Budgets.vue（预算管理）

```
┌──────────────────────────────────────────────────┐
│  [2026年 ▼] [6月 ▼]                [批量设置预算]    │
├──────────────────────────────────────────────────┤
│  el-table:                                       │
│  分类 | 预算金额 | 已花费 | 剩余 | 使用率             │
│  🍜 餐饮 | ¥3,000 (可编辑) | ¥2,500 | ¥500 | ████████░░ 83% │
│  🚗 交通 | ¥1,000 | ¥600 | ¥400 | ██████░░░░ 60%   │
│  🛒 购物 | ¥2,000 | ¥2,200 | -¥200 | ██████████ 110% ⚠️ │
│  ...                                               │
└──────────────────────────────────────────────────┘
```

**进度条颜色规则：**
- 绿色（success）：< 60%
- 黄色（warning）：60% - 80%
- 红色（danger）：> 80%

### 6.6 Members.vue（成员管理）

```
┌──────────────────────────────────────────────────┐
│                                    [+ 新增成员]    │
├──────────────────────────────────────────────────┤
│  el-table:                                       │
│  头像 | 名称 | 颜色 | 状态 | 操作                    │
│  👨 | 爸爸 | 🔵 | 启用 | 编辑 停用                   │
│  👩 | 妈妈 | 🟣 | 启用 | 编辑 停用                   │
│  👧 | 女儿 | 🟡 | 启用 | 编辑 停用                   │
└──────────────────────────────────────────────────┘
```

**弹窗字段：**
- 名称（el-input）
- 头像（el-select 选择 Emoji 或 el-input 手动输入）
- 颜色（el-color-picker）

### 6.7 Categories.vue（分类管理）

```
┌──────────────────────────────────────────────────┐
│  [支出分类] [收入分类]              [+ 新增分类]      │
├──────────────────────────────────────────────────┤
│  el-table:                                       │
│  图标 | 分类名称 | 颜色 | 状态 | 排序 | 操作           │
│  🍜 | 餐饮 | 🔴 | 启用 | 1 | 编辑 停用              │
│  🚗 | 交通 | 🟠 | 启用 | 2 | 编辑 停用              │
│  🏠 | 住房 | 🟡 | 启用 | 3 | 编辑 停用              │
│  ...                                               │
└──────────────────────────────────────────────────┘
```

**弹窗字段：**
- 分类名称（el-input）
- 图标（el-select 选择 Emoji 或 el-input）
- 颜色（el-color-picker）
- 排序权重（el-input-number）

---

## 第七章：核心依赖清单

### 7.1 Python 后端依赖（requirements.txt）

| 包名 | 版本 | 用途 |
|------|------|------|
| fastapi | >=0.115 | Web 框架 |
| uvicorn[standard] | >=0.34 | ASGI 服务器 |
| sqlalchemy | >=2.0 | ORM |
| alembic | >=1.14 | 数据库迁移 |
| aiosqlite | >=0.20 | 异步 SQLite 驱动 |
| pydantic | >=2.10 | 数据验证（FastAPI 内置） |
| pydantic-settings | >=2.7 | 环境变量配置 |
| python-multipart | >=0.0.18 | 表单数据解析 |
| openpyxl | >=3.1 | Excel (.xlsx) 生成 |
| python-dateutil | >=2.9 | 日期解析工具 |
| httpx | >=0.28 | 测试客户端 |
| pytest | >=8.0 | 测试框架 |
| pytest-asyncio | >=0.24 | 异步测试支持 |

### 7.2 前端依赖（package.json）

| 包名 | 版本 | 用途 |
|------|------|------|
| vue | ^3.5 | 核心框架 |
| vue-router | ^4.5 | 客户端路由 |
| pinia | ^3.0 | 状态管理 |
| element-plus | ^2.14 | UI 组件库 |
| @element-plus/icons-vue | ^2.3 | 图标集 |
| echarts | ^6.1 | 图表库 |
| vue-echarts | ^8.0 | ECharts Vue3 封装 |
| axios | ^1.7 | HTTP 客户端 |
| dayjs | ^1.11 | 日期格式化（Element Plus 依赖） |

### 7.3 前端开发依赖

| 包名 | 版本 | 用途 |
|------|------|------|
| vite | ^8.0 | 构建工具 |
| @vitejs/plugin-vue | ^5.2 | Vue SFC 支持 |
| typescript | ^5.7 | 类型检查 |
| vue-tsc | ^2.2 | Vue 类型检查 |
| sass | ^1.83 | SCSS 支持 |
| unplugin-auto-import | ^0.19 | 自动导入 Vue/Element Plus API |
| unplugin-vue-components | ^0.28 | 自动导入 Element Plus 组件 |

---

## 第八章：Docker 部署方案

### 8.1 backend/Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["sh", "-c", "alembic upgrade head && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000"]
```

### 8.2 frontend/Dockerfile（多阶段构建）

```dockerfile
# 阶段 1：构建
FROM node:22-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# 阶段 2：Nginx 运行
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
```

### 8.3 frontend/nginx.conf

```nginx
server {
    listen 80;
    root /usr/share/nginx/html;
    index index.html;

    # SPA 路由回退
    location / {
        try_files $uri $uri/ /index.html;
    }

    # API 请求代理到后端
    location /api/ {
        proxy_pass http://backend:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

### 8.4 docker-compose.yml

```yaml
version: "3.9"

services:
  backend:
    build: ./backend
    container_name: zxy-home-backend
    ports:
      - "8000:8000"
    volumes:
      - db-data:/app/data
    environment:
      - DATABASE_URL=sqlite+aiosqlite:///./data/home_tool.db
      - CORS_ORIGINS=http://localhost:5173,http://localhost:80
    restart: unless-stopped

  frontend:
    build: ./frontend
    container_name: zxy-home-frontend
    ports:
      - "80:80"
    depends_on:
      - backend
    restart: unless-stopped

volumes:
  db-data:
```

### 8.5 本地开发模式

开发时不使用 Docker，直接本地运行：

```bash
# 后端（热重载）
cd backend
uvicorn app.main:app --reload --port 8000

# 前端（HMR）
cd frontend
npm run dev  # 端口 5173，通过 vite.config.ts 代理 /api 到 localhost:8000
```

### 8.6 .env.example

```env
# 后端配置
DATABASE_URL=sqlite+aiosqlite:///./data/home_tool.db
CORS_ORIGINS=http://localhost:5173,http://localhost:80

# 前端配置（构建时）
VITE_API_BASE_URL=/api
```

---

## 第九章：跨机器部署方案

### 9.1 局域网内其他电脑访问

1. 在当前机器上启动服务：
   ```bash
   docker-compose up -d --build
   ```
2. 查看当前机器的局域网 IP（如 `192.168.1.100`）
3. 其他电脑浏览器访问：`http://192.168.1.100:80`
4. 数据完全存储在当前机器的 Docker volume 中

### 9.2 迁移到另一台机器

1. 将项目代码推送到 Git 仓库
2. 在新机器上安装 Docker 和 Docker Compose
3. 拉取代码并构建：
   ```bash
   git clone <仓库地址>
   cd zxy-home-tool
   docker-compose up -d --build
   ```
4. 如需迁移历史数据，将 `backend/data/home_tool.db` 文件拷贝到新机器对应目录

### 9.3 部署到云服务器

1. 云服务器（如阿里云、腾讯云）安装 Docker + Docker Compose
2. 拉取代码，构建运行：
   ```bash
   docker-compose up -d --build
   ```
3. 配置安全组/防火墙，开放 80 端口
4. **可选增强：**
   - 绑定域名
   - 申请免费 SSL 证书（Let's Encrypt）
   - 配置 Nginx HTTPS 反向代理

### 9.4 数据备份

- SQLite 数据库为单文件 `backend/data/home_tool.db`
- **手动备份：** 直接拷贝该文件
- **自动备份：** 使用 cron 定时任务
  ```bash
  # 每天凌晨 3 点备份数据库
  0 3 * * * cp /path/to/home_tool.db /path/to/backup/home_tool_$(date +\%Y\%m\%d).db
  ```
- **云备份：** 定期上传到 OSS/S3 等云存储

---

## 第十章：扩展性设计

### 10.1 模块化架构

当前架构天然支持模块化扩展：

- **后端：** `api/router.py` 聚合子路由，新模块只需新增 `api/xxx.py` + `services/xxx.py` + `models/xxx.py` 并在 router 中注册
- **前端：** `router/index.ts` 新增路由 + `Sidebar.vue` 新增菜单项即可
- **数据库：** 新增表不影响现有表结构

### 10.2 未来可扩展模块

| 模块 | 说明 | 技术复用 |
|------|------|---------|
| 家务分配 | 分配家庭任务，追踪完成情况 | 复用成员管理 |
| 家庭库存 | 记录家庭物品，保质期提醒 | 新增独立模块 |
| 日程管理 | 家庭日历、事件提醒 | 新增独立模块 |
| 健康记录 | 体重、运动、用药记录 | 复用成员管理 + 图表组件 |
| 家庭相册 | 照片管理和分类 | 新增独立模块 |
| 水电燃气记录 | 抄表记录、用量趋势 | 复用分类 + 图表 + 报表模式 |

### 10.3 数据库迁移路径

SQLAlchemy 抽象了数据库方言，切换数据库只需修改 `DATABASE_URL`：

```env
# SQLite（当前）
DATABASE_URL=sqlite+aiosqlite:///./data/home_tool.db

# PostgreSQL（未来）
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/home_tool
```

无需修改任何应用代码，仅需：
1. 更新 `requirements.txt` 添加 `asyncpg`
2. 修改环境变量
3. 运行 `alembic upgrade head`

### 10.4 认证系统预留

`dependencies.py` 中预留 `get_current_user` 依赖注入点：
- 初期：返回默认用户，无需认证
- 后期：接入 JWT Token 或 Session 认证，所有路由自动生效，无需修改路由代码

### 10.5 分类系统扩展

`categories.type` 字段支持任意值，未来可新增分类类型：
- `chore` — 家务类型
- `inventory` — 库存分类
- `health` — 健康记录分类

无需修改现有分类表结构。
