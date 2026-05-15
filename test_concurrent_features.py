import requests
import time

print("=== 测试高并发处理功能 ===\n")

base_url = "http://127.0.0.1:8000"

# 请注意：要使这些测试成功运行，需要先启动Redis服务和Celery worker
# 启动Redis服务: redis-server
# 启动Celery worker: celery -A smile worker -l info

print("高并发功能测试说明:")
print("1. 首先需要启动Redis服务器")
print("2. 然后启动Celery worker: celery -A smile worker -l info")
print("3. 之后才能正常使用异步任务功能")
print()

print("可用的异步任务API端点:")
print("- POST /api/concurrent/submit-task/: 提交异步任务")
print("- GET /api/concurrent/task-status/: 获取任务状态")
print("- POST /api/concurrent/process-large-dataset/: 处理大数据集")
print()

print("任务类型:")
print("- train_model: 训练价格预测模型")
print("- batch_update: 批量更新市场数据")
print("- generate_report: 生成价格趋势报告")
print("- process_large_dataset: 处理大数据集")
print("- cleanup_old_records: 清理旧记录")
print()

print("示例请求:")
print("提交任务:")
print(f"  POST {base_url}/api/concurrent/submit-task/")
print("  Body: {\"action\": \"train_model\"}")
print()
print("查询任务状态:")
print(f"  GET {base_url}/api/concurrent/task-status/?task_id=TASK_ID")
print()
print("处理大数据集:")
print(f"  POST {base_url}/api/concurrent/process-large-dataset/")
print("  Body: {\"total_items\": 1000}")
print()

print("要完整测试这些功能，请按照以下步骤操作:")
print("1. 确保Redis服务正在运行")
print("2. 启动Celery worker: celery -A smile worker -l info")
print("3. 然后再进行功能测试")