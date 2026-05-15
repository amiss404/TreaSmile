import os
from celery import Celery
from django.conf import settings

# 设置默认的Django设置模块
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smile.settings')

app = Celery('smile')

# 使用字符串配置，这样worker不需要序列化设置对象
app.config_from_object('django.conf:settings', namespace='CELERY')

# 自动从已注册的Django应用中发现任务
app.autodiscover_tasks()

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')