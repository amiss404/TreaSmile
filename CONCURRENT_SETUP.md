# 高并发处理系统部署说明

## Windows环境部署指南

### 1. 安装Redis

在Windows上安装Redis有几种方式：

#### 方法一：使用Chocolatey（推荐）
```bash
choco install redis-64
redis-server --service-install
redis-server --service-start
```

#### 方法二：下载Redis for Windows
1. 访问 https://github.com/tporadowski/redis/releases
2. 下载最新版本的Redis压缩包
3. 解压到目录（例如：C:\redis）
4. 以管理员身份运行命令提示符，执行：
```cmd
cd C:\redis
redis-server.exe redis.windows.conf
```

#### 方法三：使用WSL（Windows Subsystem for Linux）
```bash
wsl
sudo apt update && sudo apt install redis-server
sudo systemctl start redis-server
```

### 2. 启动Celery Worker

在项目根目录（E:\smile）打开新的命令提示符窗口，运行：

```bash
celery -A smile worker -l info --pool=solo
```

注意：在Windows上使用`--pool=solo`参数可以避免某些兼容性问题。

### 3. 启动Celery Beat（可选，用于定时任务）

```bash
celery -A smile beat -l info
```

### 4. 验证部署

1. 确保Django开发服务器正在运行：
```bash
python manage.py runserver 8000
```

2. 确保Redis服务正在运行（可以通过`redis-cli ping`确认）

3. 运行测试脚本验证功能：
```bash
python test_async_tasks.py
```

## Docker部署（可选）

如果遇到Windows部署问题，也可以使用Docker：

### docker-compose.yml
```yaml
version: '3.8'

services:
  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
  
  web:
    build: .
    ports:
      - "8000:8000"
    depends_on:
      - redis
    environment:
      - CELERY_BROKER_URL=redis://redis:6379/0
      - CELERY_RESULT_BACKEND=redis://redis:6379/0
  
  worker:
    build: .
    command: celery -A smile worker -l info
    depends_on:
      - redis
    environment:
      - CELERY_BROKER_URL=redis://redis:6379/0
      - CELERY_RESULT_BACKEND=redis://redis:6379/0
```

## 常见问题解决

### 1. Windows上的Celery兼容性问题
- 使用`--pool=solo`参数
- 或者升级到最新版本的Celery

### 2. Redis连接问题
- 确认Redis服务已启动
- 检查防火墙设置
- 验证端口6379是否被占用

### 3. Django与Celery通信问题
- 确认settings.py中的Celery配置正确
- 检查网络连接

## 生产环境部署建议

### 1. 使用Supervisor管理进程（Linux）
```ini
[program:celery-worker]
command=celery -A smile worker -l info
directory=/path/to/your/project
user=www-data
numprocs=1
stdout_logfile=/var/log/celery/worker.log
stderr_logfile=/var/log/celery/worker.log
autostart=true
autorestart=true
startsecs=10
```

### 2. 配置多个Worker节点
```bash
# 启动多个worker以提高并发能力
celery multi start 4 -A smile -l info --pidfile=/tmp/celery%I.pid --logfile=/tmp/celery%I.log
```

### 3. 监控工具
- Flower: `pip install flower`，然后运行 `celery -A smile flower`
- 可以通过浏览器访问监控Celery任务状态

## 性能调优建议

1. 根据服务器CPU核心数调整worker数量
2. 配置合适的并发池大小
3. 使用Redis集群处理大量任务
4. 合理设置任务超时时间和重试策略
5. 使用优先级队列处理紧急任务

## 故障排除

如果异步任务没有按预期工作，请检查：

1. Redis服务是否运行
2. Celery worker是否启动
3. Django和Celery是否使用相同的Broker URL
4. 任务函数是否正确注册
5. 日志中是否有错误信息