# Epic 1：权限与资源档案管理（管理员）

目标：构建系统基础数据结构与权限隔离机制。

## Feature 1.1：RBAC 权限体系

### Story 1.1.1

**作为管理员，我想要维护系统角色并分配权限，以实现不同用户的功能隔离**

#### Task

**数据库**

- Task：设计 `users` 表

- Task：设计 `roles` 表

- Task：设计 `permissions` 表

- Task：设计 `role_permissions` 关系表

- Task：设计 `user_roles` 关系表

**后端**

- Task：开发角色 CRUD API

- Task：开发权限 CRUD API

- Task：实现角色权限绑定接口

- Task：实现用户角色分配接口

- Task：实现权限校验中间件

**前端**

- Task：开发角色管理页面

- Task：开发权限分配 UI

- Task：实现菜单动态权限渲染

- Task：实现路由级权限控制

### Story 1.1.2

**作为管理员，我想要为特定用户分配角色**

#### Task

**后端**

- Task：开发用户角色分配 API

- Task：实现用户角色修改接口

- Task：实现角色查询接口

**前端**

- Task：开发用户管理页面

- Task：实现用户角色分配弹窗

- Task：实现用户角色列表展示

## Feature 1.2：数字化资源档案

### Story 1.2.1

**作为管理员，我想登记自习室及所属院系**

#### Task

**数据库**

- Task：设计 `departments` 表

- Task：设计 `study_rooms` 表

**后端**

- Task：实现自习室 CRUD API

- Task：实现院系 CRUD API

- Task：实现院系-自习室关联

**前端**

- Task：开发自习室管理页面

- Task：开发院系管理页面

- Task：实现自习室列表展示

**数据**

- Task：支持批量导入自习室数据

- Task：实现数据校验逻辑

### Story 1.2.2

**作为管理员，我想为座位标记特殊属性**

#### Task

**数据库**

- Task：设计 `seats` 表

- Task：设计 `seat_attributes` 表

**后端**

- Task：实现座位 CRUD API

- Task：实现座位属性管理 API

- Task：实现批量导入座位接口

**前端**

- Task：开发座位属性配置 UI

- Task：开发座位平面图编辑器

- Task：实现座位属性可视化展示

# Epic 2：座位预订与个人管理（学生）

目标：实现学生端核心预约流程。

## Feature 2.1：智能搜索与预订

### Story 2.1.1

**学生按条件搜索座位**

#### Task

**数据库**

- Task：设计 `seat_reservations` 表

- Task：设计时间索引优化查询

**后端**

- Task：开发多条件查询 API

- Task：实现时间冲突检测

- Task：实现座位可用性计算逻辑

**前端**

- Task：开发搜索筛选 UI

- Task：开发自习室座位可视化页面

- Task：实现座位实时状态刷新

### Story 2.1.2

**学生最多预约 4 小时**

#### Task

**后端**

- Task：实现预约创建 API

- Task：实现预约时长校验

- Task：实现最大预约时长配置参数

**数据库**

- Task：设计预约时间字段

- Task：实现唯一约束防止重复预约

**前端**

- Task：开发预约时间选择组件

- Task：实现预约确认界面

## Feature 2.2：履约提醒与快速预订

### Story 2.2.1

**预约提醒**

#### Task

**后端**

- Task：开发提醒任务调度

- Task：实现预约提醒逻辑

**消息服务**

- Task：集成邮件通知服务

- Task：集成微信通知接口

**前端**

- Task：实现提醒开关设置

### Story 2.2.2

**快速重复预约**

#### Task

**后端**

- Task：开发历史预约查询 API

- Task：开发快速预约 API

**前端**

- Task：开发历史预约列表

- Task：实现一键再次预约功能

# Epic 3：座位周转与运营监控（运营者）

目标：提高座位利用率。

## Feature 3.1：自动化周转管理

### Story 3.1.1

**迟到 15 分钟自动释放座位**

#### Task

**后端**

- Task：实现签到 API

- Task：实现预约状态机

**定时任务**

- Task：编写定时扫描任务

- Task：实现超时自动取消逻辑

**数据库**

- Task：记录签到时间

- Task：记录取消原因

### Story 3.1.2

**违约记录**

#### Task

**数据库**

- Task：设计 `violation_records` 表

**后端**

- Task：实现违约记录写入逻辑

- Task：实现学生信誉分计算

**前端**

- Task：开发违约记录查询页面

# Epic 4：智能化交互

## Feature 4.1：自然语言问答

### Story 4.1.1

**自然语言搜索座位**

#### Task

**AI**

- Task：设计自然语言意图 schema

- Task：开发 LLM 解析服务

**后端**

- Task：实现自然语言查询 API

- Task：将意图转换为数据库查询

**前端**

- Task：开发聊天式查询 UI

### Story 4.1.2

**对话查询预约**

#### Task

**后端**

- Task：实现用户预约查询 API

**AI**

- Task：实现意图识别（查询预约）

**前端**

- Task：开发对话 UI

# Epic 5：系统基础设施

**目标：**

提供系统运行所需的基础能力，包括认证、部署等机制，使系统能够稳定上线运行。

## Feature 5.1：用户认证与登录系统

### Story 5.1.1

**作为用户，运营，管理员等，我希望能够通过账号密码登录系统，以便访问对应功能。**

#### Task

**数据库**

- Task：设计 `users` 用户表（账号、密码、状态等）

- Task：设计 `login_logs` 登录日志表

**后端**

- Task：实现登录 API

- Task：实现密码加密存储（bcrypt）

- Task：实现 JWT Token 生成

- Task：实现 Token 解析与校验中间件

- Task：实现用户登出逻辑

**前端**

- Task：开发登录页面

- Task：实现 Token 存储与自动登录

- Task：实现登录状态校验

### Story 5.1.2

**作为用户，我希望系统能够自动保持登录状态，以减少重复登录。**

#### Task

- Task：实现 Refresh Token 机制

- Task：实现 Token 过期刷新

- Task：实现前端自动刷新 Token

- Task：实现登录过期跳转逻辑

## Feature 5.2：日志与审计系统

### Story 5.2.1

**作为管理员，我希望系统记录关键操作日志，以便追踪系统行为。**

#### Task

**数据库**

- Task：设计 `operation_logs` 操作日志表

**后端**

- Task：实现操作日志记录中间件

- Task：记录用户关键操作（预约、取消、权限变更）

- Task：实现日志查询 API

**前端**

- Task：开发日志查询页面

- Task：实现日志筛选功能

## Feature 5.3：部署与 CI/CD

### Story 5.3.1

**作为开发者，我希望代码提交后能够自动构建和部署。**

#### Task

**DevOps**

- Task：配置 Git 仓库

- Task：编写 CI Pipeline

- Task：实现自动化构建

- Task：实现自动化测试

### Story 5.3.2

**作为运维人员，我希望系统可以快速部署和扩展。**

#### Task

**基础设施**

- Task：编写 Dockerfile

- Task：编写 Docker Compose 部署脚本

**部署**

- Task：实现容器化部署

- Task：配置 Nginx 反向代理

- Task：配置 HTTPS