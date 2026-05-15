from django.core.management.base import BaseCommand
from api.price_predictor import predictor
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = '重新训练价格预测模型'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='强制重新训练模型，即使模型已训练',
        )

    def handle(self, *args, **options):
        self.stdout.write('开始训练价格预测模型...')
        
        try:
            if options['force'] or not predictor.is_trained:
                result = predictor.train()
                if 'error' in result:
                    self.stdout.write(
                        self.style.ERROR(f'模型训练失败: {result["error"]}')
                    )
                else:
                    self.stdout.write(
                        self.style.SUCCESS(f'模型训练完成: {result}')
                    )
            else:
                self.stdout.write(
                    self.style.WARNING('模型已训练，跳过训练步骤 (使用 --force 参数强制重新训练)')
                )
                
        except Exception as e:
            logger.error(f'模型训练过程中发生错误: {e}', exc_info=True)
            self.stdout.write(
                self.style.ERROR(f'模型训练过程中发生错误: {e}')
            )