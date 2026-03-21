import random

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from apps.rbac.models import Permission, Role, UserRole


class Command(BaseCommand):
    help = '批量生成 RBAC 测试样例数据（权限、角色、用户）'

    def add_arguments(self, parser):
        parser.add_argument(
            '--users',
            type=int,
            default=30,
            help='要生成的测试用户数量，默认 30'
        )
        parser.add_argument(
            '--password',
            type=str,
            default='123456',
            help='测试用户默认密码，默认 123456'
        )
        parser.add_argument(
            '--prefix',
            type=str,
            default='demo_user',
            help='测试用户名名前缀，默认 demo_user'
        )
        parser.add_argument(
            '--seed',
            type=int,
            default=20260321,
            help='随机种子，默认 20260321（保证可重复）'
        )

    def handle(self, *args, **options):
        users_count = max(0, options['users'])
        password = options['password']
        prefix = options['prefix']
        seed = options['seed']

        rng = random.Random(seed)

        self.stdout.write(self.style.SUCCESS('=' * 64))
        self.stdout.write(self.style.SUCCESS('开始生成测试样例数据'))
        self.stdout.write(self.style.SUCCESS('=' * 64))

        self.stdout.write('\n1) 生成扩展示例权限...')
        extra_permissions = [
            ('dashboard.view', '查看仪表盘', '查看系统仪表盘'),
            ('dashboard.export', '导出仪表盘数据', '导出统计数据'),
            ('notice.manage', '公告管理', '创建和维护公告'),
            ('notice.view', '查看公告', '查看公告列表'),
            ('report.view', '查看报表', '查看统计报表'),
            ('report.export', '导出报表', '导出统计报表'),
            ('reservation.approve', '审批预约', '审批用户预约申请'),
            ('reservation.reject', '驳回预约', '驳回用户预约申请'),
            ('user.disable', '禁用用户', '禁用或启用用户账号'),
            ('user.reset_password', '重置密码', '重置用户登录密码'),
        ]

        created_permissions = 0
        for code, name, desc in extra_permissions:
            _, created = Permission.objects.get_or_create(
                code=code,
                defaults={'name': name, 'description': desc}
            )
            if created:
                created_permissions += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'   新增权限 {created_permissions} 条，当前权限总数 {Permission.objects.count()} 条'
            )
        )

        self.stdout.write('\n2) 生成扩展示例角色...')
        extra_roles = [
            ('operator', '运营人员', '运营岗位，侧重预约与公告管理'),
            ('auditor', '审计人员', '审计岗位，侧重日志与报表查看'),
            ('service', '客服人员', '客服岗位，侧重用户服务'),
            ('assistant', '助教', '助教岗位，侧重签到和预约辅助'),
        ]

        all_permissions = list(Permission.objects.all())
        created_roles = 0
        for code, name, desc in extra_roles:
            role, created = Role.objects.get_or_create(
                code=code,
                defaults={'name': name, 'description': desc}
            )
            if created:
                created_roles += 1

            # 给扩展角色分配 3~8 个随机权限
            if all_permissions:
                selected = rng.sample(all_permissions, k=min(len(all_permissions), rng.randint(3, 8)))
                role.permissions.set(selected)

        self.stdout.write(
            self.style.SUCCESS(
                f'   新增角色 {created_roles} 个，当前角色总数 {Role.objects.count()} 个'
            )
        )

        self.stdout.write('\n3) 生成测试用户并分配角色...')
        roles = list(Role.objects.all())
        if not roles:
            self.stdout.write(self.style.ERROR('   未找到角色，请先执行 init_rbac'))
            return

        role_map = {item.code: item for item in roles}

        # 业务化角色配比：学生 > 教师 > 助教/运营/客服 > 审计 > 管理员
        weighted_role_codes = [
            ('student', 45),
            ('teacher', 20),
            ('assistant', 10),
            ('operator', 10),
            ('service', 8),
            ('auditor', 5),
            ('admin', 2),
        ]
        weighted_roles = [
            (role_map[code], weight)
            for code, weight in weighted_role_codes
            if code in role_map
        ]

        if not weighted_roles:
            weighted_roles = [(role, 1) for role in roles]

        role_codes = [item[0].code for item in weighted_roles]
        role_weights = [item[1] for item in weighted_roles]

        # 根据岗位生成更真实的账号命名与邮箱域名
        username_builders = {
            'student': lambda idx: f'stu{2022 + (idx % 5)}{1000 + idx:04d}',
            'teacher': lambda idx: f'teacher_{200 + idx:03d}',
            'assistant': lambda idx: f'assistant_{300 + idx:03d}',
            'operator': lambda idx: f'operator_{400 + idx:03d}',
            'service': lambda idx: f'service_{500 + idx:03d}',
            'auditor': lambda idx: f'auditor_{600 + idx:03d}',
            'admin': lambda idx: f'admin_{700 + idx:03d}',
        }
        email_domains = {
            'student': 'student.campus.local',
            'teacher': 'teacher.campus.local',
            'assistant': 'assistant.campus.local',
            'operator': 'ops.campus.local',
            'service': 'service.campus.local',
            'auditor': 'audit.campus.local',
            'admin': 'admin.campus.local',
        }

        created_users = 0
        updated_users = 0
        sample_accounts = []

        for i in range(1, users_count + 1):
            role_code = rng.choices(role_codes, weights=role_weights, k=1)[0]
            role = role_map.get(role_code, rng.choice(roles))
            username_builder = username_builders.get(role.code)

            if username_builder:
                username = f'{prefix}_{username_builder(i)}'
            else:
                username = f'{prefix}_{i:03d}'

            domain = email_domains.get(role.code, 'example.com')
            email = f'{username}@{domain}'

            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'is_staff': role.code in {'admin', 'operator'},
                    'is_active': True,
                }
            )

            if created:
                user.set_password(password)
                user.save()
                created_users += 1
            else:
                user.email = email
                user.is_staff = role.code in {'admin', 'operator'}
                user.is_active = True
                user.save()
                updated_users += 1

            UserRole.objects.update_or_create(user=user, defaults={'role': role})

            if len(sample_accounts) < 8:
                sample_accounts.append((username, role.name))

        self.stdout.write(
            self.style.SUCCESS(
                f'   新建用户 {created_users} 个，更新已有用户 {updated_users} 个'
            )
        )

        self.stdout.write('\n4) 数据统计...')
        self.stdout.write(f'   用户总数: {User.objects.count()}')
        self.stdout.write(f'   权限总数: {Permission.objects.count()}')
        self.stdout.write(f'   角色总数: {Role.objects.count()}')
        self.stdout.write(f'   用户角色关系总数: {UserRole.objects.count()}')

        self.stdout.write('\n示例登录账户（密码同 --password 参数）:')
        for username, role_name in sample_accounts:
            self.stdout.write(f'   {username} / {password} ({role_name})')

        self.stdout.write('\n可重复执行命令示例:')
        self.stdout.write(
            '   python manage.py generate_sample_data --users 50 --password 123456 --prefix biz'
        )
        self.stdout.write(self.style.SUCCESS('\n样例数据生成完成。'))
