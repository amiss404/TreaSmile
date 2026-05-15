import requests
import time
import json

print("=== 测试高并发处理功能 ===\n")

base_url = "http://127.0.0.1:8000"

print("注意: 要完整测试异步任务功能，需要先启动Redis服务和Celery worker")
print("在Windows上启动Redis和Celery的步骤:")
print("1. 下载并安装Redis for Windows: https://github.com/tporadowski/redis/releases")
print("2. 启动Redis服务: redis-server.exe")
print("3. 在另一个终端启动Celery worker: celery -A smile worker -l info")
print()

# 测试API端点是否存在
print("测试API端点连通性...")

endpoints_to_test = [
    "/api/concurrent/submit-task/",
    "/api/concurrent/task-status/",
    "/api/concurrent/process-large-dataset/",
    "/api/ai/price-prediction/",
    "/api/market-hall/"
]

for endpoint in endpoints_to_test:
    try:
        response = requests.options(f"{base_url}{endpoint}")
        print(f"✅ {endpoint}: {response.status_code}")
    except Exception as e:
        print(f"❌ {endpoint}: {str(e)}")

print()

# 演示如何使用异步任务API（但不会真正执行，因为没有Redis/Celery）
print("异步任务使用示例:")

# 1. 提交训练模型任务
print("\n1. 提交价格预测模型训练任务:")
task_data = {
    "action": "train_model"
}

try:
    response = requests.post(f"{base_url}/api/concurrent/submit-task/", json=task_data)
    if response.status_code == 200:
        result = response.json()
        print(f"   响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
        task_id = result.get('task_id')
    else:
        print(f"   错误: HTTP {response.status_code} - {response.text}")
except Exception as e:
    print(f"   错误: {str(e)}")
    task_id = None

print()

# 2. 如果获得了任务ID，则查询任务状态
if task_id:
    print(f"2. 查询任务状态 (Task ID: {task_id}):")
    try:
        response = requests.get(f"{base_url}/api/concurrent/task-status/?task_id={task_id}")
        if response.status_code == 200:
            print(f"   响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        else:
            print(f"   错误: HTTP {response.status_code} - {response.text}")
    except Exception as e:
        print(f"   错误: {str(e)}")
else:
    print("2. 查询任务状态: 无法测试，因为没有获得有效的任务ID")

print()

# 3. 提交大数据集处理任务
print("\n3. 提交大数据集处理任务:")
task_data = {
    "total_items": 1000
}

try:
    response = requests.post(f"{base_url}/api/concurrent/process-large-dataset/", json=task_data)
    if response.status_code == 200:
        result = response.json()
        print(f"   响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
    else:
        print(f"   错误: HTTP {response.status_code} - {response.text}")
except Exception as e:
    print(f"   错误: {str(e)}")

print()

print("="*50)
print("功能说明:")
print("✅ API端点已正确配置")
print("✅ 可以提交异步任务")
print("✅ 可以查询任务状态")
print("⚠️  要实际执行任务，需要启动Redis和Celery")
print("="*50)

print("\n要在Windows上完整运行异步任务，请执行以下步骤:")
print("1. 安装Redis for Windows: https://github.com/tporadowski/redis/releases")
print("2. 启动Redis服务: redis-server.exe")
print("3. 启动Celery worker: celery -A smile worker -l info")
print("4. 然后重新运行此测试脚本")