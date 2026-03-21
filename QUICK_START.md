# P0 模块 A 快速启动指南

## 启动

### 后端

```bash
cd backend
source .venv/bin/activate
python manage.py migrate
python manage.py init_rbac
python manage.py generate_sample_data --users 40 --password 123456 --prefix biz
python manage.py runserver 0.0.0.0:8000
```

后端地址: http://localhost:8000

### 前端

```bash
cd frontend
npm install
npm run dev
```

前端地址: http://localhost:5173

## 测试账号

默认账号:

| 用户名  | 密码   | 角色   |
| ------- | ------ | ------ |
| admin   | 123456 | 管理员 |
| teacher | 123456 | 教师   |
| student | 123456 | 学生   |

批量样例账号（执行 generate_sample_data 后）:

| 用户名示例       | 密码   | 角色示例 |
| ---------------- | ------ | -------- |
| biz_stu20231001  | 123456 | 学生     |
| biz_teacher_205  | 123456 | 教师     |
| biz_operator_401 | 123456 | 运营人员 |

## Api测试说明

1. 启动后端
2. 直接使用Apifox中的接口进行测试

## 前端验证路径

1. 使用 admin 登录前端
2. 进入以下页面验证操作:
   - /admin/users
   - /admin/roles
   - /admin/permissions
3. 验证新增、编辑、删除、权限绑定、重置密码等功能

## 文档

- 精简功能说明: docs/FEATURES.md
- 详细实现记录: docs/implementation/P0-ModuleA-RBAC.md
- 验证清单: docs/implementation/VERIFICATION_CHECKLIST.md

最后更新: 2026-03-21
