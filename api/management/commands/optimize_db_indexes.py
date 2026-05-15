from django.core.management.base import BaseCommand
from django.db import connection

class Command(BaseCommand):
    help = '为市场数据表创建优化的数据库索引'

    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            # 为现有字段添加索引（如果不存在）
            indexes = [
                ('idx_category', 'market_hall', 'category'),
                ('idx_addr', 'market_hall', 'addr'),
                ('idx_price', 'market_hall', 'price'),
                ('idx_create_time', 'market_hall', 'create_time'),
                ('idx_product', 'market_hall', 'product'),
            ]
            
            for idx_name, table, column in indexes:
                try:
                    cursor.execute(f"SHOW INDEX FROM {table} WHERE Key_name = '{idx_name}'")
                    result = cursor.fetchone()
                    if not result:
                        cursor.execute(f"CREATE INDEX {idx_name} ON {table} ({column})")
                        self.stdout.write(
                            self.style.SUCCESS(f'成功创建索引: {idx_name} ON {table}({column})')
                        )
                    else:
                        self.stdout.write(
                            self.style.WARNING(f'索引已存在: {idx_name}')
                        )
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'创建索引 {idx_name} 时出错: {e}')
                    )
            
            # 创建复合索引
            composite_indexes = [
                ('idx_category_addr', 'market_hall', 'category, addr'),
                ('idx_product_category', 'market_hall', 'product, category'),
                ('idx_create_time_category', 'market_hall', 'create_time, category'),
                ('idx_create_time_addr', 'market_hall', 'create_time, addr'),
            ]
            
            for idx_name, table, columns in composite_indexes:
                try:
                    cursor.execute(f"SHOW INDEX FROM {table} WHERE Key_name = '{idx_name}'")
                    result = cursor.fetchone()
                    if not result:
                        cursor.execute(f"CREATE INDEX {idx_name} ON {table} ({columns})")
                        self.stdout.write(
                            self.style.SUCCESS(f'成功创建复合索引: {idx_name} ON {table}({columns})')
                        )
                    else:
                        self.stdout.write(
                            self.style.WARNING(f'复合索引已存在: {idx_name}')
                        )
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'创建复合索引 {idx_name} 时出错: {e}')
                    )
            
        self.stdout.write(
            self.style.SUCCESS('数据库索引优化完成!')
        )