#!/usr/bin/env python
"""
初始化脚本 - 创建测试管理员账户、角色和权限
使用方法: 在 backend 目录执行
python manage.py shell < scripts/init_rbac.py
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from apps.rbac.models import Permission, Role, RolePermission, UserRole

def init_permissions():
    """初始化权限"""
    permissions_data = [
        # 系统管理权限
        ('system.manage', '系统管理', '系统管理权限'),
        ('user.manage', '用户管理', '管理用户'),
        ('user.view', '查看用户', '查看用户列表'),
        ('role.manage', '角色管理', '管理角色'),
        ('role.view', '查看角色', '查看角色列表'),
        ('permission.manage', '权限管理', '管理权限'),
        ('permission.view', '查看权限', '查看权限列表'),
        
        # 资源管理权限
        ('resource.manage', '资源管理', '资源管理权限'),
        ('department.manage', '院系管理', '管理院系'),
        ('room.manage', '自习室管理', '管理自习室'),
        ('seat.manage', '座位管理', '管理座位'),
        
        # 预约权限
        ('reservation.view', '查看预约', '查看自己的预约'),
        ('reservation.manage', '预约管理', '管理所有预约'),
        ('checkin.manage', '签到管理', '进行签到操作'),
        
        # 审计权限
        ('audit.view', '查看日志', '查看审计日志'),
        ('audit.login', '登录日志', '查看登录日志'),
        ('audit.operations', '操作日志', '查看操作日志'),
    ]
    
    created_count = 0
    for code, name, description in permissions_data:
        perm, created = Permission.objects.get_or_create(
            code=code,
            defaults={
                'name': name,
                'description': description
            }
        )
        if created:
            print(f'✓ Created permission: {code}')
            created_count += 1
        else:
            print(f'- Permission already exists: {code}')
    
    return created_count

def init_roles():
    """初始化角色"""
    roles_data = [
        ('admin', '管理员', '系统管理员，拥有全部权限'),
        ('teacher', '教师', '教师角色'),
        ('student', '学生', '学生角色'),
    ]
    
    created_count = 0
    for code, name, description in roles_data:
        role, created = Role.objects.get_or_create(
            code=code,
            defaults={
                'name': name,
                'description': description
            }
        )
        if created:
            print(f'✓ Created role: {code}')
            created_count += 1
        else:
            print(f'- Role already exists: {code}')
    
    # 绑定权限到角色
    admin_role = Role.objects.get(code='admin')
    all_permissions = Permission.objects.all()
    admin_role.permissions.set(all_permissions)
    print(f'✓ Bound {all_permissions.count()} permissions to admin role')
    
    # 为 teacher 和 student 角色分配权限
    teacher_perms = Permission.objects.filter(
        code__in=['reservation.view', 'checkin.manage', 'audit.view']
    )
    teacher_role = Role.objects.get(code='teacher')
    teacher_role.permissions.set(teacher_perms)
    print(f'✓ Bound {teacher_perms.count()} permissions to teacher role')
    
    student_perms = Permission.objects.filter(code='reservation.view')
    student_role = Role.objects.get(code='student')
    student_role.permissions.set(student_perms)
    print(f'✓ Bound {student_perms.count()} permissions to student role')
    
    return created_count

def init_users():
    """初始化测试用户"""
    users_data = [
        ('admin', '123456', 'admin@example.com', 'admin'),
        ('teacher', '123456', 'teacher@example.com', 'teacher'),
        ('student', '123456', 'student@example.com', 'student'),
    ]
    
    created_count = 0
    for username, password, email, role_code in users_data:
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': email,
                'is_staff': role_code == 'admin'
            }
        )
        if created:
            user.set_password(password)
            user.save()
            print(f'✓ Created user: {username}')
            created_count += 1
        else:
            print(f'- User already exists: {username}')
        
        # 分配角色
        role = Role.objects.get(code=role_code)
        user_role, role_created = UserRole.objects.get_or_create(
            user=user,
            defaults={'role': role}
        )
        if role_created:
            print(f'  ✓ Assigned role "{role_code}" to user "{username}"')
        else:
            user_role.role = role
            user_role.save()
            print(f'  ✓ Updated role to "{role_code}" for user "{username}"')
    
    return created_count

if __name__ == '__main__':
    print('=' * 60)
    print('初始化 RBAC 系统')
    print('=' * 60)
    
    print('\n1. 初始化权限...')
    perm_count = init_permissions()
    print(f'   Created: {perm_count}, Total: {Permission.objects.count()}')
    
    print('\n2. 初始化角色...')
    role_count = init_roles()
    print(f'   Created: {role_count}, Total: {Role.objects.count()}')
    
    print('\n3. 初始化用户...')
    user_count = init_users()
    print(f'   Created: {user_count}, Total: {User.objects.count()}')
    
    print('\n' + '=' * 60)
    print('测试账户信息:')
    print('=' * 60)
    print('管理员 (admin):')
    print('  - 用户名: admin')
    print('  - 密码: 123456')
    print('  - 权限: 全部')
    print()
    print('教师 (teacher):')
    print('  - 用户名: teacher')
    print('  - 密码: 123456')
    print('  - 权限: 查看预约、签到管理、查看日志')
    print()
    print('学生 (student):')
    print('  - 用户名: student')
    print('  - 密码: 123456')
    print('  - 权限: 查看预约')
    print('=' * 60)
    print('✓ 初始化完成！')
