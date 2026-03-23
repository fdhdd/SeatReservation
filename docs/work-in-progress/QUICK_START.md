# P0 模块 A 快速启动指南

## 启动

### 后端

```bash
cd backend
source .venv/bin/activate
python manage.py migrate
python manage.py rbac_setup --with-sample --users 10 --password 123456 --prefix biz
# 仅重建样例（按 prefix 清理后生成）
# python manage.py rbac_setup --with-sample --skip-init --reset-sample --users 10 --prefix biz
# 重建样例并重建扩展角色/权限（非生产环境）
# python manage.py rbac_setup --with-sample --skip-init --reset-all --users 10 --prefix biz
python manage.py runserver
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

批量样例账号（执行 rbac_setup --with-sample 后）:

| 用户名示例           | 密码   | 角色示例 |
| -------------------- | ------ | -------- |
| biz_开心的苹果_001   | 123456 | 学生     |
| biz_疯狂的电风扇_002 | 123456 | 教师     |
| biz_明亮的台灯_003   | 123456 | 运营人员 |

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
