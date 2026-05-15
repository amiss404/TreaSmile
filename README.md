# 农产品价格预测系统

这是一个基于Django的高性能农产品价格预测系统，利用机器学习技术分析历史数据并预测未来价格趋势。系统经过全面优化，具有高并发处理能力和卓越的性能表现。

## 主要功能

- Django REST API接口
- 农产品价格数据管理
- 基于机器学习的价格预测
- 数据可视化
- 高并发处理能力
- 智能缓存机制
- 性能监控

## 技术栈

- Django 4.2.27
- Django REST Framework
- MySQL数据库 (mysqlclient)
- Scikit-learn 机器学习库
- Pandas 数据处理
- Celery + Redis 异步任务处理
- drf-spectacular API文档生成
- django-redis 缓存系统
- 自定义性能监控中间件

## 安装依赖

```bash
pip install -i https://mirrors.aliyun.com/pypi/simple/ -r requirements.txt
```

## 启动服务

1. 启动Django开发服务器：
```bash
python manage.py runserver
```

2. 启动Redis服务（确保已安装）：
```bash
redis-server
```

3. 启动Celery worker：
```bash
celery -A smile worker -l info --pool=solo
```

## 优化功能

### 1. 智能缓存系统
- API响应缓存，减少数据库查询
- 查询结果缓存，提高重复请求性能
- Redis后端存储缓存数据

### 2. 数据库优化
- 自定义模型管理器，提供优化的查询方法
- 数据库索引优化，加速查询速度
- 复合索引支持复杂查询场景

### 3. 性能监控
- 内置性能监控中间件
- 慢查询检测和日志记录
- 请求处理时间统计

### 4. 管理命令
- `python manage.py optimize_db_indexes` - 优化数据库索引
- `python manage.py train_price_model` - 重新训练价格预测模型
- `python manage.py train_price_model --force` - 强制重新训练模型

## API接口

### 1. 获取市场数据列表
- `GET /api/market-data/` - 获取所有市场数据（支持缓存）

### 2. 获取单个市场数据详情
- `GET /api/market-data/<id>/` - 获取指定ID的市场数据（支持缓存）

### 3. 价格预测接口
- `POST /api/price-predict/` - 预测特定产品价格

### 4. 价格趋势接口
- `GET /api/price-trend/` - 获取价格趋势数据（支持缓存和限制参数）
- 支持 `limit` 参数控制返回记录数量（默认50，最大1000）

### 5. 高并发处理接口
- `POST /api/concurrent/submit-task/` - 提交异步任务
- `GET /api/concurrent/task-status/` - 查询任务状态
- `POST /api/concurrent/process-large-dataset/` - 处理大数据集

### 6. API文档
- `GET /api/schema/` - JSON格式的API Schema
- `GET /api/docs/` - Swagger UI界面

## 价格预测功能

系统使用Random Forest回归算法分析以下特征：
- 产品类别
- 地区
- 历史价格
- 时间因素

### 优化特性
- 输入参数验证
- 错误处理和日志记录
- 历史数据缓存
- 预测结果缓存

## 高并发处理

系统采用Celery + Redis架构处理长时间运行的任务：
- 价格预测模型训练
- 大数据集处理
- 批量数据更新
- 报告生成
- 旧数据清理

## 性能优化

### 1. 数据库查询优化
- 使用 `select_related()` 和 `prefetch_related()` 减少查询次数
- 自定义查询集提供常用查询方法
- 数据库索引优化

### 2. 缓存策略
- API响应缓存（5-10分钟）
- 数据库查询结果缓存
- 历史价格数据缓存

### 3. 序列化优化
- 自定义序列化器优化数据格式
- 时间字段格式化处理
- 数字类型转换

## 配置

### 数据库配置
系统连接到本地MySQL数据库，配置信息在 `smile/settings.py` 中。

### 缓存配置
使用Redis作为缓存后端，配置在 `smile/settings.py` 中。

### 机器学习模型
价格预测模型位于 `api/price_predictor.py`，使用scikit-learn实现。

## 项目结构

```
smile/
├── smile/                 # 项目配置
│   ├── __init__.py
│   ├── settings.py       # 项目设置（含缓存配置）
│   ├── urls.py          # URL路由
│   ├── wsgi.py
│   └── celery.py        # Celery配置
├── api/                  # API应用
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py        # 优化的数据模型
│   ├── views.py         # 优化的视图函数（含缓存）
│   ├── serializers.py   # 优化的序列化器
│   ├── urls.py          # API路由
│   ├── tests.py         # 单元测试
│   ├── middleware.py    # 性能监控中间件
│   ├── price_predictor.py # 价格预测器
│   ├── tasks.py         # Celery任务
│   └── concurrent_views.py # 并发视图
├── api/management/commands/ # 管理命令
│   ├── optimize_db_indexes.py # 数据库优化命令
│   └── train_price_model.py # 模型训练命令
├── manage.py            # Django管理脚本
├── requirements.txt     # 依赖包列表
├── API_DOC.md           # API详细文档
├── README.md           # 项目说明
└── CONCURRENT_SETUP.md # 并发处理设置说明
```

## 使用示例

### 价格预测API调用示例：

```json
{
  "category": "蔬菜",
  "addr": "北京",
  "product": "白菜",
  "days_ahead": 7
}
```

### 返回结果示例：

```json
{
  "predicted_price": 3.25,
  "category": "蔬菜",
  "addr": "北京",
  "product": "白菜",
  "days_ahead": 7,
  "historical_prices": [...],
  "message": "预测成功: 白菜 在 北京 的 蔬菜 类别 7 天后的价格预计为 3.25 元"
}
```

### 价格趋势API调用示例（带限制参数）：

```bash
GET /api/price-trend/?category=蔬菜&addr=北京&product=白菜&limit=100
```

## 错误处理

系统实现了完善的错误处理机制：
- 输入验证（包括数据类型和范围验证）
- 异常捕获和日志记录
- 错误响应格式化
- 重试机制（对于异步任务）

## 测试

运行单元测试：
```bash
python manage.py test
```

## 部署建议

1. 使用生产级Web服务器（如Gunicorn）
2. 配置反向代理（如Nginx）
3. 使用生产级数据库和Redis实例
4. 配置安全设置
5. 设置日志管理和监控
6. 使用负载均衡器处理高并发请求