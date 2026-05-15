from django.core.management.base import BaseCommand
from django.db import connection
from django.conf import settings


class Command(BaseCommand):
    help = '测试MySQL连接并列出当前数据库的所有表'

    def handle(self, *args, **options):
        self.stdout.write('正在测试数据库连接...')
        
        try:
            # 测试数据库连接
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                
            if result:
                self.stdout.write(
                    self.style.SUCCESS('数据库连接成功！')
                )
            else:
                self.stdout.write(
                    self.style.ERROR('数据库连接失败！')
                )
                return
            
            # 获取数据库名称
            db_name = settings.DATABASES['default']['NAME']
            self.stdout.write(f'正在查询数据库: {db_name}')
            
            # 获取所有表名
            with connection.cursor() as cursor:
                # 对于MySQL，使用SHOW TABLES查询
                cursor.execute("SHOW TABLES")
                tables = cursor.fetchall()
                
            if tables:
                self.stdout.write(f'找到 {len(tables)} 张表:')
                for i, table in enumerate(tables, 1):
                    table_name = table[0]
                    self.stdout.write(f'{i}. {table_name}')
                    
                    # 获取表结构信息
                    with connection.cursor() as desc_cursor:
                        desc_cursor.execute(f"DESCRIBE `{table_name}`")
                        columns = desc_cursor.fetchall()
                        
                        self.stdout.write(f'   字段信息:')
                        for col in columns:
                            field_name = col[0]
                            field_type = col[1]
                            null_allowed = col[2]
                            key_type = col[3]  # PRI表示主键
                            default_val = col[4]
                            extra = col[5]
                            
                            # 标记主键
                            is_pk = " (主键)" if key_type == "PRI" else ""
                            
                            self.stdout.write(f'     - {field_name}: {field_type}{is_pk}')
            else:
                self.stdout.write('数据库中没有找到任何表')
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'发生错误: {str(e)}')
            )