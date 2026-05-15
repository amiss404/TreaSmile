# 依赖包说明

## 核心依赖

### Django==4.2.27
- Python Web框架，提供MVC架构
- 处理HTTP请求/响应
- ORM数据库操作

### mysqlclient==2.2.7
- MySQL数据库驱动
- Django与MySQL数据库之间的连接桥梁

### djangorestframework==3.16.1
- Django REST API框架
- 提供API序列化、认证、权限等功能
- 构建RESTful API接口

### drf-spectacular==0.29.0
- 自动生成API文档
- 提供Swagger UI界面
- OpenAPI 3.0规范支持

### django-filter==25.1
- Django查询过滤框架
- 支持复杂的数据库查询过滤
- API接口参数过滤功能

## 缓存与异步处理

### django-redis==6.0.0
- Django Redis缓存后端
- 提供高性能缓存解决方案
- 支持会话存储

### celery==5.6.3
- 分布式任务队列系统
- 异步任务处理
- 定时任务调度

### redis==7.0.1
- 内存数据结构存储
- 用作Celery的消息代理和结果后端
- 提供高速缓存服务

## 数据科学与机器学习

### pandas==2.3.3
- 数据分析和处理库
- 提供DataFrame数据结构
- 数据清洗和预处理

### scikit-learn==1.6.1
- 机器学习库
- 提供各种机器学习算法
- 模型训练和预测功能

### numpy==2.0.2
- 数值计算基础库
- 支持大型多维数组运算
- 为scikit-learn提供底层支持

## 数据库连接

### PyMySQL==1.1.3
- 纯Python MySQL客户端
- 在mysqlclient不可用时的替代方案
- 提供数据库连接功能