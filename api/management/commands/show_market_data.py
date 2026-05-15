from django.core.management.base import BaseCommand
from api.models import MarketHall

class Command(BaseCommand):
    help = '显示数据库中MarketHall表的数据统计'

    def handle(self, *args, **options):
        total_count = MarketHall.objects.count()
        self.stdout.write(f'市场大厅数据总数: {total_count}')

        if total_count > 0:
            # 显示前5条记录作为示例
            sample_records = MarketHall.objects.all()[:5]
            self.stdout.write('\n前5条数据示例:')
            self.stdout.write('-' * 80)
            for record in sample_records:
                self.stdout.write(
                    f'ID: {record.id}, '
                    f'产品: {record.product}, '
                    f'价格: {record.price}, '
                    f'类别: {record.category}, '
                    f'地址: {record.addr}'
                )

            # 按类别统计
            self.stdout.write('\n按类别统计:')
            categories = MarketHall.objects.values_list('category', flat=True).distinct()
            for category in categories:
                count = MarketHall.objects.filter(category=category).count()
                self.stdout.write(f'  {category}: {count} 条')