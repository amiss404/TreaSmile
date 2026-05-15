import pymysql
import sys

def test_mysql_connection():
    try:
        # 从settings.py获取数据库配置
        import os
        import sys
        sys.path.append('E:/smile')
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smile.settings')
        
        from smile.settings import DATABASES
        
        db_config = DATABASES['default']
        
        print(f"正在尝试连接到MySQL数据库...")
        print(f"主机: {db_config['HOST']}")
        print(f"端口: {db_config['PORT']}")
        print(f"数据库: {db_config['NAME']}")
        print(f"用户: {db_config['USER']}")
        
        # 连接到数据库
        connection = pymysql.connect(
            host=db_config['HOST'],
            port=int(db_config['PORT']),
            user=db_config['USER'],
            password=db_config['PASSWORD'],
            database=db_config['NAME']
        )
        
        print("\n✅ 数据库连接成功！")
        
        with connection.cursor() as cursor:
            # 获取所有表名
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            
            print(f"\n数据库 '{db_config['NAME']}' 中共有 {len(tables)} 张表:")
            print("="*80)
            
            for i, table in enumerate(tables, 1):
                table_name = table[0]
                print(f"\n{i}. 表名: {table_name}")
                print("-" * 40)
                
                # 获取表结构
                cursor.execute(f"DESCRIBE `{table_name}`")
                columns = cursor.fetchall()
                
                print("   字段详情:")
                for col in columns:
                    field_name = col[0]      # 字段名
                    field_type = col[1]      # 字段类型
                    null_allowed = col[2]    # 是否允许NULL
                    key_type = col[3]        # 键类型 (如 PRI 表示主键)
                    default_val = col[4]     # 默认值
                    extra = col[5]           # 额外信息
                    
                    # 判断是否为主键
                    is_primary_key = " (主键)" if key_type == "PRI" else ""
                    
                    print(f"     • {field_name}: {field_type}{is_primary_key}")
        
        connection.close()
        print(f"\n🎉 完成！成功获取了数据库 '{db_config['NAME']}' 的所有表结构信息。")
        
    except ImportError:
        print("❌ 错误: 缺少PyMySQL模块，请先安装: pip install PyMySQL")
    except Exception as e:
        print(f"❌ 连接失败: {str(e)}")

if __name__ == "__main__":
    test_mysql_connection()