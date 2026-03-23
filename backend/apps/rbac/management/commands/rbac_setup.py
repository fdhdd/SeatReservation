import os

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = '初始化 RBAC，并可选生成样例数据'

    @staticmethod
    def _is_production_environment():
        settings_module = os.environ.get('DJANGO_SETTINGS_MODULE', '')
        return settings_module == 'config.settings.prod' or settings_module.endswith('.prod')

    def add_arguments(self, parser):
        parser.add_argument(
            '--with-sample',
            action='store_true',
            help='在初始化完成后生成样例数据'
        )
        parser.add_argument(
            '--skip-init',
            action='store_true',
            help='跳过 init_rbac，仅执行样例数据生成（通常与 --with-sample 一起使用）'
        )
        parser.add_argument(
            '--users',
            type=int,
            default=30,
            help='样例用户数量，默认 30'
        )
        parser.add_argument(
            '--password',
            type=str,
            default='123456',
            help='样例用户默认密码，默认 123456'
        )
        parser.add_argument(
            '--prefix',
            type=str,
            default='demo_user',
            help='样例用户名前缀，默认 demo_user'
        )
        parser.add_argument(
            '--seed',
            type=int,
            default=20260321,
            help='随机种子，默认 20260321'
        )
        parser.add_argument(
            '--reset-sample',
            action='store_true',
            help='按 prefix 清理样例用户及关联后再生成（仅在 --with-sample 时生效）'
        )
        parser.add_argument(
            '--reset-all',
            action='store_true',
            help='清理样例用户及样例扩展角色/权限后再生成（仅在 --with-sample 时生效）'
        )

    def handle(self, *args, **options):
        with_sample = options['with_sample']
        skip_init = options['skip_init']
        reset_sample = options['reset_sample']
        reset_all = options['reset_all']

        if reset_sample and reset_all:
            raise CommandError('参数冲突：--reset-sample 与 --reset-all 不能同时使用')

        if (reset_sample or reset_all) and self._is_production_environment():
            raise CommandError('生产环境禁止执行 reset 操作，请移除 --reset-sample/--reset-all')

        if (reset_sample or reset_all) and not with_sample:
            self.stdout.write(
                self.style.WARNING('检测到 reset 参数，但未设置 --with-sample，本次不会执行样例重建')
            )

        self.stdout.write(self.style.SUCCESS('=' * 64))
        self.stdout.write(self.style.SUCCESS('RBAC 统一初始化入口'))
        self.stdout.write(self.style.SUCCESS('=' * 64))

        if not skip_init:
            self.stdout.write('\n1) 执行 init_rbac ...')
            call_command('init_rbac')
        else:
            self.stdout.write(self.style.WARNING('\n1) 跳过 init_rbac（--skip-init）'))

        if with_sample:
            self.stdout.write('\n2) 执行 generate_sample_data ...')
            call_command(
                'generate_sample_data',
                users=options['users'],
                password=options['password'],
                prefix=options['prefix'],
                seed=options['seed'],
                reset_sample=reset_sample,
                reset_all=reset_all,
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    '\n2) 未生成样例数据（如需生成请添加 --with-sample）'
                )
            )

        self.stdout.write(self.style.SUCCESS('\n执行完成。'))
