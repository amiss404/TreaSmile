import os
import subprocess
import sys
from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    help = '启动Celery worker和beat服务'

    def add_arguments(self, parser):
        parser.add_argument(
            '--worker',
            action='store_true',
            help='启动Celery worker',
        )
        parser.add_argument(
            '--beat',
            action='store_true',
            help='启动Celery beat (定时任务)',
        )
        parser.add_argument(
            '--all',
            action='store_true',
            help='同时启动worker和beat',
        )

    def handle(self, *args, **options):
        if options['all'] or options['worker']:
            self.stdout.write('启动Celery worker...')
            worker_cmd = [
                sys.executable, '-m', 'celery',
                '-A', 'smile',
                'worker',
                '-l', 'info',
                '--pool=solo'  # 使用solo池以避免Windows上的某些问题
            ]
            subprocess.run(worker_cmd)

        if options['beat']:
            self.stdout.write('启动Celery beat...')
            beat_cmd = [
                sys.executable, '-m', 'celery',
                '-A', 'smile',
                'beat',
                '-l', 'info',
                '--scheduler', 'django_celery_beat.schedulers:DatabaseScheduler'
            ]
            subprocess.run(beat_cmd)