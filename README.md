# Bug Tracker - Bug追踪系统

一个基于 Python + FastAPI + Vue + WebView 的 Bug 管理系统。

## 功能特性

### 系统管理模块
- **用户管理**: 用户的增删改查，支持角色分配和状态管理
- **项目管理**: 项目的增删改查，支持项目代码和描述管理
- **权限管理**: 基于角色的权限控制
- **默认角色**: 超级管理员、开发、测试、产品、项目经理
- **默认用户**: 5个默认用户（admin, dev, tester, product, pm）

### Bug管理模块
- **Bug增删改查**: 完整的Bug管理功能
- **状态流转**: 
  - 新建 → 已指派 → 进行中 → 已修复 → 已验证 → 已关闭
  - 支持重新打开功能
- **指派管理**: 支持将Bug指派给指定开发人员
- **详细信息**: 
  - 标题、描述
  - 严重程度（致命、严重、一般、轻微）
  - 优先级（紧急、高、中、低）
  - 测试环境
  - 复现步骤、预期结果、实际结果
- **历史记录**: 记录Bug的所有变更历史
- **评论功能**: 支持对Bug添加评论

## 技术栈

### 后端
- **Python 3.8+**
- **FastAPI**: 现代、快速的Web框架
- **SQLAlchemy**: ORM框架
- **SQLite**: 数据库（可替换为MySQL/PostgreSQL）
- **JWT**: 身份认证
- **bcrypt**: 密码加密

### 前端
- **Vue 3**: 渐进式JavaScript框架
- **Vue Router 4**: 路由管理
- **Pinia**: 状态管理
- **Element Plus**: UI组件库
- **Axios**: HTTP客户端
- **Vite**: 构建工具

### 桌面端
- **pywebview**: WebView桌面应用框架

## 项目结构

```
tester/
├── backend/                 # 后端FastAPI应用
│   ├── app/
│   │   ├── models/          # 数据库模型
│   │   ├── routers/         # API路由
│   │   ├── schemas/         # Pydantic模型
│   │   ├── services/        # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── config.py        # 配置
│   │   ├── database.py      # 数据库连接
│   │   ├── init_data.py     # 初始化数据
│   │   └── main.py          # 应用入口
│   └── requirements.txt
├── frontend/                # 前端Vue应用
│   ├── src/
│   │   ├── api/             # API接口
│   │   ├── layouts/         # 布局组件
│   │   ├── router/          # 路由配置
│   │   ├── stores/          # 状态管理
│   │   ├── utils/           # 工具函数
│   │   ├── views/           # 页面组件
│   │   ├── App.vue          # 根组件
│   │   └── main.js          # 入口文件
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── desktop/                 # WebView桌面应用
│   ├── main.py              # 桌面应用入口
│   └── requirements.txt
├── init_db.py               # 数据库初始化脚本
├── start_backend.py         # 后端启动脚本
└── README.md
```

## 快速开始

### 环境要求
- Python 3.8+
- Node.js 16+
- npm 或 yarn

### 1. 克隆项目
```bash
cd d:\tester
```

### 2. 安装后端依赖
```bash
cd backend
pip install -r requirements.txt
```

### 3. 初始化数据库
```bash
cd d:\tester
python init_db.py
```

这将创建数据库表并初始化默认角色和用户。

### 4. 安装前端依赖
```bash
cd frontend
npm install
```

### 5. 启动开发服务器

**方式一：分别启动后端和前端**

启动后端（在 backend 目录）：
```bash
cd d:\tester
python start_backend.py
```
后端地址: http://127.0.0.1:8000
API文档: http://127.0.0.1:8000/docs

启动前端（在 frontend 目录，新开终端）：
```bash
cd frontend
npm run dev
```
前端地址: http://localhost:3000

**方式二：使用WebView桌面应用**

安装桌面端依赖：
```bash
cd desktop
pip install -r requirements.txt
```

启动桌面应用：
```bash
cd desktop
python main.py
```

### 默认用户账号

| 用户名 | 密码 | 角色 | 说明 |
|--------|------|------|------|
| admin | admin123 | 超级管理员 | 拥有所有权限 |
| dev | dev123 | 开发 | 修复Bug |
| tester | tester123 | 测试 | 创建和验证Bug |
| product | product123 | 产品 | 需求管理 |
| pm | pm123 | 项目经理 | 项目管理 |

## Bug状态流转

```
新建(open)
    ↓ 指派
已指派(assigned)
    ↓ 开始修复
进行中(in_progress)
    ↓ 修复完成
已修复(fixed)
    ↓ 验证通过
已验证(verified)
    ↓ 关闭
已关闭(closed)
    ↓ 重新打开（验证失败）
重新打开(reopened) → 进行中
```

## API接口

### 认证接口
- `POST /auth/login` - 用户登录
- `GET /auth/me` - 获取当前用户信息

### 用户管理
- `GET /users/` - 获取用户列表
- `POST /users/` - 创建用户
- `GET /users/{id}` - 获取用户详情
- `PUT /users/{id}` - 更新用户
- `DELETE /users/{id}` - 删除用户
- `GET /users/roles/` - 获取角色列表

### 项目管理
- `GET /projects/` - 获取项目列表
- `POST /projects/` - 创建项目
- `GET /projects/{id}` - 获取项目详情
- `PUT /projects/{id}` - 更新项目
- `DELETE /projects/{id}` - 删除项目

### Bug管理
- `GET /bugs/` - 获取Bug列表
- `POST /bugs/` - 创建Bug
- `GET /bugs/{id}` - 获取Bug详情
- `PUT /bugs/{id}` - 更新Bug
- `POST /bugs/{id}/assign` - 指派Bug
- `POST /bugs/{id}/fix` - 标记修复
- `POST /bugs/{id}/close` - 关闭Bug
- `POST /bugs/{id}/reopen` - 重新打开
- `POST /bugs/{id}/comments/` - 添加评论
- `GET /bugs/{id}/comments/` - 获取评论

## 生产部署

### 后端部署
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 前端构建
```bash
cd frontend
npm install
npm run build
```
构建产物将输出到 `frontend/dist` 目录

### 数据库迁移
生产环境建议使用 Alembic 进行数据库迁移管理。

## 许可证

MIT License
