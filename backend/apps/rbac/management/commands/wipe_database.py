import os

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = '危险操作：清空全库数据（默认不重建样例）'

    @staticmethod
    def _is_production_environment():
        settings_module = os.environ.get('DJANGO_SETTINGS_MODULE', '')
        return settings_module == 'config.settings.prod' or settings_module.endswith('.prod')

    def add_arguments(self, parser):
        parser.add_argument(
            '--confirm-code',
            type=str,
            default='',
            help='危险确认码，必须输入 WIPE_ALL_DATA 才会执行',
        )
        parser.add_argument(
            '--with-rbac-seed',
            action='store_true',
            help='清库后执行 rbac_setup 进行基础初始化',
        )
        parser.add_argument(
            '--with-sample',
            action='store_true',
            help='配合 --with-rbac-seed 使用，初始化后生成样例数据',
        )
        parser.add_argument(
            '--users',
            type=int,
            default=30,
            help='样例用户数量，默认 30（仅 with-sample 生效）',
        )
        parser.add_argument(
            '--password',
            type=str,
            default='123456',
            help='样例用户默认密码，默认 123456（仅 with-sample 生效）',
        )
        parser.add_argument(
            '--prefix',
            type=str,
            default='demo_user',
            help='样例用户名前缀，默认 demo_user（仅 with-sample 生效）',
        )
        parser.add_argument(
            '--seed',
            type=int,
            default=20260321,
            help='随机种子，默认 20260321（仅 with-sample 生效）',
        )

    def handle(self, *args, **options):
        if self._is_production_environment() or not settings.DEBUG:
            raise CommandError('当前环境禁止执行全库清空（生产/非调试环境）')

        confirm_code = options['confirm_code']
        if confirm_code != 'WIPE_ALL_DATA':
            raise CommandError('确认码错误：请显式传入 --confirm-code WIPE_ALL_DATA')

        self.stdout.write(self.style.WARNING('=' * 68))
        self.stdout.write(self.style.WARNING('即将执行全库清空（flush），该操作不可恢复'))
        self.stdout.write(self.style.WARNING('=' * 68))

        call_command('flush', interactive=False, verbosity=options.get('verbosity', 1))

        self.stdout.write(self.style.SUCCESS('✓ 全库数据已清空'))

        if options['with_rbac_seed']:
            self.stdout.write(self.style.SUCCESS('\n开始执行 rbac_setup 初始化...'))
            call_command(
                'rbac_setup',
                with_sample=options['with_sample'],
                users=options['users'],
                password=options['password'],
                prefix=options['prefix'],
                seed=options['seed'],
            )

        self.stdout.write(self.style.SUCCESS('\n执行完成。'))
