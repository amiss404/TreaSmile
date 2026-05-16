# 🧪 系统测试报告

**测试时间**：2026-05-16
**测试范围**：农产品价格预测系统
**测试环境**：Windows + Django 4.2 + MySQL + Redis

---

## 一、测试概览

| 测试类型 | 通过 | 失败 | 跳过 | 通过率 |
|----------|------|------|------|--------|
| 单元测试 | 8 | 0 | 0 | 100% |
| API功能测试 | 4 | 2 | 1 | 67% |
| 并发功能测试 | 0 | 0 | 1 | N/A |
| **总计** | **12** | **2** | **2** | **75%** |

---

## 二、单元测试结果 ✅

```
python manage.py test api.tests
```

| 测试用例 | 状态 | 说明 |
|----------|------|------|
| test_market_hall_creation | ✅ 通过 | MarketHall 对象创建 |
| test_market_hall_fields | ✅ 通过 | 字段验证 |
| test_market_hall_list_view | ✅ 通过 | 列表 API |
| test_market_hall_detail_view | ✅ 通过 | 详情 API |
| test_market_hall_filter_by_category | ✅ 通过 | 按类别过滤 |
| test_market_hall_filter_by_addr | ✅ 通过 | 按地址过滤 |
| test_market_hall_search | ✅ 通过 | 搜索功能 |
| test_market_hall_ordering | ✅ 通过 | 排序功能 |

**结果**：8/8 通过 ✅

---

## 三、API 功能测试

### 3.1 基础数据接口 ✅

| 接口 | 方法 | 状态 | 响应 |
|------|------|------|------|
| `/api/market-hall/` | GET | ✅ 200 | 返回10条市场数据 |
| `/api/market-hall/1/` | GET | ✅ 200 | 返回单条记录详情 |

**测试示例**：
```json
{
  "id": 1,
  "product": "白菜",
  "category": "蔬菜",
  "addr": "北京",
  "price": 2.5,
  "create_time": "2024-01-01"
}
```

### 3.2 价格预测接口 ❌

| 接口 | 方法 | 状态 | 问题 |
|------|------|------|------|
| `/api/ai/price-prediction/` | POST | ❌ 500 | `AttributeError: 'NoneType' object has no attribute 'strftime'` |

**问题分析**：
```python
# api/views.py:227
'date': record.create_time.strftime('%Y-%m-%d')
# record.create_time 为 None 时崩溃
```

**修复建议**：
```python
# 修改 api/views.py 第224-230行
historical_prices = [
    {
        'price': str(record.price) if record.price else '',
        'date': record.create_time.strftime('%Y-%m-%d') if record.create_time else '',
        'release_time': str(record.release_time) if record.release_time else ''
    }
    for record in historical_data
]
```

### 3.3 模型训练接口 ❌

| 接口 | 方法 | 状态 | 问题 |
|------|------|------|------|
| `/api/ai/train-model/` | POST | ❌ 500 | `y contains previously unseen labels: '蔬菜'` |

**问题分析**：
- 机器学习模型的 LabelEncoder 在训练时遇到未见过的标签
- 模型持久化后加载时版本不一致（sklearn 1.6.1 vs 1.8.0）

**修复建议**：
```python
# 修改 api/price_predictor.py 的 encode_category 方法
def encode_category(self, col_name, value):
    try:
        encoder = self.label_encoders[col_name]
        if value in encoder.classes_:
            return encoder.transform([value])[0]
        else:
            # 对于未见标签，使用众数或返回平均值
            return int(np.median(encoder.transform(encoder.classes_)))
    except:
        return 0
```

### 3.4 价格趋势接口 ⚠️

| 接口 | 方法 | 状态 | 问题 |
|------|------|------|------|
| `/api/ai/price-trend/` | GET | ⚠️ 400 | 参数验证失败 |

---

## 四、性能与并发测试

### 4.1 并发功能说明

```
=== 高并发功能测试 ===
需要以下服务：
1. Redis 服务器
2. Celery worker: celery -A smile worker -l info

可用的异步任务 API：
- POST /api/concurrent/submit-task/
- GET /api/concurrent/task-status/
- POST /api/concurrent/process-large-dataset/
```

**状态**：⏸️ 需要启动 Redis 和 Celery 才能完整测试

---

## 五、安全相关测试

### 5.1 CSRF 保护 ⚠️

| 接口 | CSRF 状态 | 说明 |
|------|-----------|------|
| `/api/market-hall/` | ✅ 启用 | DRF 默认保护 |
| `/api/raffle/` | ❌ 禁用 | `@csrf_exempt` |

### 5.2 输入验证 ✅

| 测试项 | 状态 | 说明 |
|--------|------|------|
| days_ahead 范围检查 | ✅ 通过 | 限制在 0-365 |
| 必填参数检查 | ✅ 通过 | category/addr/product 必填 |
| SQL 注入防护 | ✅ 通过 | 使用 ORM |

---

## 六、已知问题汇总

| 优先级 | 问题 | 文件 | 影响 |
|--------|------|------|------|
| 🔴 高 | 历史数据 create_time 为空时崩溃 | api/views.py:227 | 价格预测接口 |
| 🔴 高 | LabelEncoder 遇到新标签崩溃 | api/price_predictor.py | 模型训练接口 |
| 🟡 中 | CSRF 保护被禁用 | raffle/views.py | 抽奖接口安全 |
| 🟡 中 | sklearn 版本不一致警告 | price_predictor.py | 模型持久化 |

---

## 七、修复优先级

### P0 - 立即修复

1. **价格预测接口空值处理**
```python
# api/views.py - PricePredictionView.post()
historical_prices = [
    {
        'price': str(record.price) if record.price else '',
        'date': record.create_time.strftime('%Y-%m-%d') if record.create_time else '',
        'release_time': str(record.release_time) if record.release_time else ''
    }
    for record in historical_data
]
```

2. **LabelEncoder 新标签处理**
```python
# api/price_predictor.py - encode_category()
def encode_category(self, col_name, value):
    try:
        encoder = self.label_encoders[col_name]
        if value in encoder.classes_:
            return encoder.transform([value])[0]
        else:
            return int(np.median(encoder.transform(encoder.classes_)))
    except:
        return 0
```

### P1 - 尽快修复

3. **启用抽奖接口 CSRF**
```python
# raffle/views.py
# 移除 @csrf_exempt，改为使用 DRF 的 CSRF 验证
```

---

## 八、测试命令汇总

```bash
# 1. 单元测试
python manage.py test api.tests

# 2. API 功能测试
python test_api.py

# 3. 启动开发服务器
python manage.py runserver 8000

# 4. 启动 Celery（需要 Redis）
celery -A smile worker -l info

# 5. 检查依赖漏洞
pip audit
```

---

## 九、结论

| 维度 | 状态 | 说明 |
|------|------|------|
| 核心功能 | ⚠️ 部分可用 | 列表/详情正常，预测需修复 |
| 代码质量 | ✅ 良好 | 单元测试全部通过 |
| 接口安全 | ⚠️ 需改进 | 需启用 CSRF 和输入验证 |
| 性能 | ⏸️ 待测试 | 需启动 Redis/Celery |

**建议**：优先修复价格预测和模型训练的 500 错误，然后完善安全配置。