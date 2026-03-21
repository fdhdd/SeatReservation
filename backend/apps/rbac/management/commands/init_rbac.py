from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from apps.rbac.models import Permission, Role, UserRole


class Command(BaseCommand):
    help = '初始化 RBAC 系统 - 创建权限、角色和测试用户'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write(self.style.SUCCESS('初始化 RBAC 系统'))
        self.stdout.write(self.style.SUCCESS('=' * 60))

        # 初始化权限
        self.stdout.write('\n1. 初始化权限...')
        permissions_data = [
            ('system.manage', '系统管理', '系统管理权限'),
            ('user.manage', '用户管理', '管理用户'),
            ('user.view', '查看用户', '查看用户列表'),
            ('role.manage', '角色管理', '管理角色'),
            ('role.view', '查看角色', '查看角色列表'),
            ('permission.manage', '权限管理', '管理权限'),
            ('permission.view', '查看权限', '查看权限列表'),
            ('resource.manage', '资源管理', '资源管理权限'),
            ('department.manage', '院系管理', '管理院系'),
            ('room.manage', '自习室管理', '管理自习室'),
            ('seat.manage', '座位管理', '管理座位'),
            ('reservation.view', '查看预约', '查看自己的预约'),
            ('reservation.manage', '预约管理', '管理所有预约'),
            ('checkin.manage', '签到管理', '进行签到操作'),
            ('audit.view', '查看日志', '查看审计日志'),
            ('audit.login', '登录日志', '查看登录日志'),
            ('audit.operations', '操作日志', '查看操作日志'),
        ]

        for code, name, description in permissions_data:
            perm, created = Permission.objects.get_or_create(
                code=code,
                defaults={'name': name, 'description': description}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'  ✓ Created permission: {code}'))
            else:
                self.stdout.write(self.style.WARNING(f'  - Permission already exists: {code}'))

        self.stdout.write(f'\n   Total permissions: {Permission.objects.count()}')

        # 初始化角色
        self.stdout.write('\n2. 初始化角色...')
        roles_data = [
            ('admin', '管理员', '系统管理员，拥有全部权限'),
            ('teacher', '教师', '教师角色'),
            ('student', '学生', '学生角色'),
        ]

        for code, name, description in roles_data:
            role, created = Role.objects.get_or_create(
                code=code,
                defaults={'name': name, 'description': description}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'  ✓ Created role: {code}'))
            else:
                self.stdout.write(self.style.WARNING(f'  - Role already exists: {code}'))

        # 绑定权限到角色
        admin_role = Role.objects.get(code='admin')
        all_permissions = Permission.objects.all()
        admin_role.permissions.set(all_permissions)
        self.stdout.write(self.style.SUCCESS(f'  ✓ Bound {all_permissions.count()} permissions to admin role'))

        teacher_perms = Permission.objects.filter(code__in=['reservation.view', 'checkin.manage', 'audit.view'])
        teacher_role = Role.objects.get(code='teacher')
        teacher_role.permissions.set(teacher_perms)
        self.stdout.write(self.style.SUCCESS(f'  ✓ Bound {teacher_perms.count()} permissions to teacher role'))

        student_perms = Permission.objects.filter(code='reservation.view')
        student_role = Role.objects.get(code='student')
        student_role.permissions.set(student_perms)
        self.stdout.write(self.style.SUCCESS(f'  ✓ Bound {student_perms.count()} permissions to student role'))

        # 初始化用户
        self.stdout.write('\n3. 初始化用户...')
        users_data = [
            ('admin', '123456', 'admin@example.com', 'admin'),
            ('teacher', '123456', 'teacher@example.com', 'teacher'),
            ('student', '123456', 'student@example.com', 'student'),
        ]

        for username, password, email, role_code in users_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'email': email, 'is_staff': role_code == 'admin'}
            )
            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(self.style.SUCCESS(f'  ✓ Created user: {username}'))
            else:
                self.stdout.write(self.style.WARNING(f'  - User already exists: {username}'))

            role = Role.objects.get(code=role_code)
            user_role, role_created = UserRole.objects.get_or_create(
                user=user,
                defaults={'role': role}
            )
            if role_created:
                self.stdout.write(self.style.SUCCESS(f'    ✓ Assigned role "{role_code}" to user "{username}"'))
            else:
                user_role.role = role
                user_role.save()
                self.stdout.write(self.style.WARNING(f'    - Updated role to "{role_code}" for user "{username}"'))

        self.stdout.write(self.style.SUCCESS('\n' + '=' * 60))
        self.stdout.write(self.style.SUCCESS('✓ 初始化完成！'))
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write(self.style.SUCCESS('测试账户信息:'))
        self.stdout.write(self.style.SUCCESS('  admin / 123456 (管理员，全部权限)'))
        self.stdout.write(self.style.SUCCESS('  teacher / 123456 (教师)'))
        self.stdout.write(self.style.SUCCESS('  student / 123456 (学生)'))
        self.stdout.write(self.style.SUCCESS('=' * 60))
