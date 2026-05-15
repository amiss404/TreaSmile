import requests
import json

# 测试带有AI前缀的价格预测API
base_url = "http://127.0.0.1:8000"

print("=== 测试带有AI前缀的价格预测API ===\n")

# 启动服务器（在实际环境中，您需要先运行 python manage.py runserver）
print("请确保已启动Django服务器 (python manage.py runserver)")
print()

# 1. 测试AI前缀的价格预测功能
print("1. 测试AI前缀的价格预测功能 (/ai/price-prediction/):")
prediction_data = {
    "category": "蔬菜",
    "addr": "北京市朝阳区", 
    "product": "白菜",
    "days_ahead": 7
}

try:
    response = requests.post(f"{base_url}/api/ai/price-prediction/", json=prediction_data)
    if response.status_code == 200:
        result = response.json()
        print(f"✅ 预测成功!")
        print(f"   预测价格: {result.get('predicted_price')} 元")
        print(f"   产品: {result.get('product')}")
        print(f"   类别: {result.get('category')}")
        print(f"   地址: {result.get('addr')}")
    else:
        print(f"❌ 预测失败，状态码: {response.status_code}")
        print(f"   错误信息: {response.json()}")
except Exception as e:
    print(f"❌ 预测请求出错: {e}")

print()

# 2. 测试AI前缀的模型训练功能
print("2. 测试AI前缀的模型训练功能 (/ai/train-model/):")
try:
    response = requests.post(f"{base_url}/api/ai/train-model/")
    if response.status_code == 200:
        result = response.json()
        if result.get('success'):
            print(f"✅ 模型训练成功!")
            print(f"   消息: {result.get('message')}")
            metrics = result.get('metrics')
            if metrics and 'r2_score' in metrics:
                print(f"   R² 得分: {metrics['r2_score']:.4f}")
        else:
            print(f"❌ 模型训练失败: {result.get('error')}")
    else:
        print(f"❌ 训练请求失败，状态码: {response.status_code}")
        print(f"   错误信息: {response.json()}")
except Exception as e:
    print(f"❌ 训练请求出错: {e}")

print()

# 3. 测试AI前缀的价格趋势功能
print("3. 测试AI前缀的价格趋势功能 (/ai/price-trend/):")
try:
    params = {"category": "蔬菜"}
    response = requests.get(f"{base_url}/api/ai/price-trend/", params=params)
    if response.status_code == 200:
        result = response.json()
        print(f"✅ 趋势查询成功!")
        print(f"   返回记录数: {result['statistics']['total_records']}")
        print(f"   平均价格: {result['statistics']['average_price']}")
    else:
        print(f"❌ 趋势查询失败，状态码: {response.status_code}")
        print(f"   错误信息: {response.json()}")
except Exception as e:
    print(f"❌ 趋势查询出错: {e}")

print("\n=== 更新后的API功能总结 ===")
print("1. 基础数据接口:")
print("   - /api/market-hall/ - 市场数据列表")
print("   - /api/market-hall/<id>/ - 市场数据详情")
print("2. AI生成的接口 (带有 /ai/ 前缀):")
print("   - /api/ai/price-prediction/ - 价格预测接口 (POST)")
print("   - /api/ai/train-model/ - 模型训练接口 (POST)")
print("   - /api/ai/price-trend/ - 价格趋势接口 (GET)")

print("\n这种前缀区分方式便于识别AI生成的功能模块。")