# API 接口文档

## 项目概述
本项目是一个农产品市场数据API，提供了农产品价格、类别、产地等相关信息的查询服务。

## API 基础URL
```
http://127.0.0.1:8000/api/
```

## 认证
当前API无需认证，所有接口均可匿名访问。

## API 接口详情

### 1. 获取市场大厅数据列表

#### 请求
- **URL**: `/market-hall/`
- **方法**: `GET`
- **参数**:
  - `page` (可选): 页码，默认为1
  - `page_size` (可选): 每页数量，默认为20
  - `category` (可选): 按类别过滤
  - `addr` (可选): 按地址过滤
  - `search` (可选): 搜索关键词（在产品名称、类别、地址中搜索）
  - `ordering` (可选): 排序字段，如 `-create_time`（按创建时间降序）、`price`（按价格升序）

#### 响应
```json
{
  "count": 1500,
  "next": "http://127.0.0.1:8000/api/market-hall/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "release_time": "2024-01-01",
      "category": "蔬菜",
      "addr": "北京市朝阳区",
      "price": "10.50",
      "create_time": "2024-01-01T10:30:00Z",
      "product": "西红柿"
    }
  ]
}
```

#### 响应字段说明
- `id`: 记录唯一标识符
- `release_time`: 发布时间
- `category`: 产品类别（如蔬菜、水果等）
- `addr`: 产地/销售地址
- `price`: 价格（decimal类型）
- `create_time`: 记录创建时间
- `product`: 产品名称

#### 示例请求
```
# 获取所有数据
GET /api/market-hall/

# 分页获取
GET /api/market-hall/?page=2&page_size=10

# 按类别过滤
GET /api/market-hall/?category=蔬菜

# 按地址过滤
GET /api/market-hall/?addr=北京

# 搜索
GET /api/market-hall/?search=西红柿

# 排序
GET /api/market-hall/?ordering=-create_time

# 组合查询
GET /api/market-hall/?category=蔬菜&addr=北京&ordering=price
```

### 2. 获取特定市场数据详情

#### 请求
- **URL**: `/market-hall/{id}/`
- **方法**: `GET`
- **参数**: 无

#### 响应
```json
{
  "id": 1,
  "release_time": "2024-01-01",
  "category": "蔬菜",
  "addr": "北京市朝阳区",
  "price": "10.50",
  "create_time": "2024-01-01T10:30:00Z",
  "product": "西红柿"
}
```

#### 示例请求
```
GET /api/market-hall/1/
```

## 错误响应

### 404 错误
当请求的资源不存在时返回：
```json
{
  "detail": "未找到。"
}
```

### 400 错误
当请求参数无效时返回：
```json
{
  "detail": "错误的请求参数。"
}
```

## 使用示例

### Python 示例
```python
import requests

# 获取市场数据列表
response = requests.get('http://127.0.0.1:8000/api/market-hall/')
data = response.json()
print(f"总记录数: {data['count']}")

# 按类别过滤
response = requests.get('http://127.0.0.1:8000/api/market-hall/?category=蔬菜')
vegetables = response.json()['results']

# 获取特定记录
response = requests.get('http://127.0.0.1:8000/api/market-hall/1/')
specific_item = response.json()
```

### JavaScript 示例
```javascript
// 获取市场数据列表
fetch('http://127.0.0.1:8000/api/market-hall/')
  .then(response => response.json())
  .then(data => console.log(`总记录数: ${data.count}`));

// 按类别过滤
fetch('http://127.0.0.1:8000/api/market-hall/?category=蔬菜')
  .then(response => response.json())
  .then(data => console.log(data.results));
```

## 技术细节

- **框架**: Django REST Framework
- **分页**: PageNumberPagination，默认每页20条
- **过滤**: 支持字段过滤和全文搜索
- **排序**: 支持多字段排序
- **机器学习**: 使用scikit-learn实现价格预测模型

## 新增价格预测功能

### 1. 价格预测接口

#### 请求
- **URL**: `/ai/price-prediction/`
- **方法**: `POST`
- **参数**:
  - `category` (必需): 产品类别
  - `addr` (必需): 地址
  - `product` (必需): 产品名称
  - `days_ahead` (可选): 预测天数，默认为0

#### 响应
```json
{
  "predicted_price": 2.50,
  "category": "蔬菜",
  "addr": "北京市朝阳区",
  "product": "白菜",
  "days_ahead": 7,
  "historical_prices": [
    {
      "price": "2.30",
      "date": "2024-01-15",
      "release_time": "2024-01-14"
    }
  ],
  "message": "预测成功: 白菜 在 北京市朝阳区 的 蔬菜 类别 7 天后的价格预计为 2.50 元"
}
```

#### 示例请求
```
POST /api/price-prediction/
{
  "category": "蔬菜",
  "addr": "北京市朝阳区",
  "product": "白菜",
  "days_ahead": 7
}
```

### 2. 模型训练接口

#### 请求
- **URL**: `/ai/train-model/`
- **方法**: `POST`
- **参数**: 无

#### 响应
```json
{
  "success": true,
  "message": "模型训练成功",
  "metrics": {
    "mse": 1.23,
    "r2_score": 0.85,
    "train_samples": 1000,
    "test_samples": 250
  }
}
```

### 3. 价格趋势接口

#### 请求
- **URL**: `/ai/price-trend/`
- **方法**: `GET`
- **参数**:
  - `category` (可选): 产品类别
  - `addr` (可选): 地址
  - `product` (可选): 产品名称

#### 响应
```json
{
  "trend_data": [
    {
      "id": 1,
      "price": "2.50",
      "date": "2024-01-15",
      "release_time": "2024-01-14",
      "product": "白菜",
      "category": "蔬菜",
      "addr": "北京市朝阳区"
    }
  ],
  "statistics": {
    "average_price": 2.45,
    "min_price": 2.10,
    "max_price": 2.80,
    "total_records": 10
  },
  "filters": {
    "category": "蔬菜",
    "addr": null,
    "product": "白菜"
  }
}
```

#### 示例请求
```
GET /api/price-trend/?category=蔬菜&product=白菜
```

## 高并发处理功能

### 1. 提交异步任务接口

#### 请求
- **URL**: `/concurrent/submit-task/`
- **方法**: `POST`
- **参数**:
  - `action` (必需): 要执行的操作
    - `train_model`: 训练价格预测模型
    - `batch_update`: 批量更新市场数据
    - `generate_report`: 生成价格趋势报告
    - `process_large_dataset`: 处理大数据集
    - `cleanup_old_records`: 清理旧记录
  - `params` (可选): 操作参数

#### 响应
```json
{
  "task_id": "abc123...",
  "status": "PENDING",
  "message": "train_model 任务已提交"
}
```

#### 示例请求
```
POST /api/concurrent/submit-task/
{
  "action": "train_model"
}
```

### 2. 获取任务状态接口

#### 请求
- **URL**: `/concurrent/task-status/`
- **方法**: `GET`
- **参数**:
  - `task_id` (必需): 任务ID

#### 响应
```json
{
  "task_id": "abc123...",
  "status": "SUCCESS",
  "result": {
    // 任务结果
  },
  "progress": {
    "current": 500,
    "total": 1000,
    "progress": 50
  }
}
```

#### 示例请求
```
GET /api/concurrent/task-status/?task_id=abc123...
```

### 3. 大数据集处理接口

#### 请求
- **URL**: `/concurrent/process-large-dataset/`
- **方法**: `POST`
- **参数**:
  - `total_items` (可选): 总项目数，默认为1000

#### 响应
```json
{
  "task_id": "abc123...",
  "status": "PENDING",
  "message": "大数据集处理任务已提交",
  "estimated_items": 1000
}
```

#### 示例请求
```
POST /api/concurrent/process-large-dataset/
{
  "total_items": 5000
}
```

## 注意事项

1. 所有价格字段以decimal格式返回
2. 时间字段以ISO 8601格式返回
3. 搜索功能支持在产品名称、类别和地址字段中进行全文匹配
4. API支持跨域请求（CORS）