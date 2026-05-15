import requests
import json

# 测试价格预测API
base_url = "http://127.0.0.1:8000"

print("=== 测试价格预测API ===\n")

# 1. 测试价格预测
print("1. 测试价格预测功能:")
prediction_data = {
    "category": "蔬菜",  # 使用数据库中存在的类别
    "addr": "北京市朝阳区",  # 使用示例地址
    "product": "白菜",  # 使用数据库中存在的产品
    "days_ahead": 7  # 预测一周后的价格
}

try:
    response = requests.post(f"{base_url}/api/price-prediction/", json=prediction_data)
    if response.status_code == 200:
        result = response.json()
        print(f"✅ 预测成功!")
        print(f"   预测价格: {result.get('predicted_price')} 元")
        print(f"   产品: {result.get('product')}")
        print(f"   类别: {result.get('category')}")
        print(f"   地址: {result.get('addr')}")
        print(f"   预测天数: {result.get('days_ahead')}")
        print(f"   消息: {result.get('message')}")
    else:
        print(f"❌ 预测失败，状态码: {response.status_code}")
        print(f"   错误信息: {response.json()}")
except Exception as e:
    print(f"❌ 预测请求出错: {e}")

print()

# 2. 测试手动训练模型
print("2. 测试手动训练模型:")
try:
    response = requests.post(f"{base_url}/api/train-model/")
    if response.status_code == 200:
        result = response.json()
        if result.get('success'):
            print(f"✅ 模型训练成功!")
            print(f"   消息: {result.get('message')}")
            metrics = result.get('metrics')
            if metrics and 'r2_score' in metrics:
                print(f"   R² 得分: {metrics['r2_score']:.4f}")
                print(f"   MSE: {metrics['mse']:.2f}")
        else:
            print(f"❌ 模型训练失败: {result.get('error')}")
    else:
        print(f"❌ 训练请求失败，状态码: {response.status_code}")
        print(f"   错误信息: {response.json()}")
except Exception as e:
    print(f"❌ 训练请求出错: {e}")

print()

# 3. 测试价格趋势
print("3. 测试价格趋势功能:")
try:
    # 使用GET请求查询白菜的价格趋势
    params = {
        "product": "白菜",
        "category": "蔬菜"
    }
    response = requests.get(f"{base_url}/api/price-trend/", params=params)
    if response.status_code == 200:
        result = response.json()
        print(f"✅ 趋势查询成功!")
        print(f"   返回记录数: {result['statistics']['total_records']}")
        print(f"   平均价格: {result['statistics']['average_price']}")
        print(f"   最低价格: {result['statistics']['min_price']}")
        print(f"   最高价格: {result['statistics']['max_price']}")
        
        if result['trend_data']:
            print(f"   最新价格: {result['trend_data'][0]['price']} 元")
            print(f"   日期: {result['trend_data'][0]['date']}")
    else:
        print(f"❌ 趋势查询失败，状态码: {response.status_code}")
        print(f"   错误信息: {response.json()}")
except Exception as e:
    print(f"❌ 趋势查询出错: {e}")

print("\n=== API功能总结 ===")
print("1. /api/price-prediction/ - 价格预测接口 (POST)")
print("   参数: category, addr, product, days_ahead")
print("2. /api/train-model/ - 手动训练模型接口 (POST)")
print("3. /api/price-trend/ - 价格趋势查询接口 (GET)")
print("   参数: category, addr, product")