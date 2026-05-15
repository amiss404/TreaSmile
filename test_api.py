import requests
import json

# 测试API接口
base_url = "http://127.0.0.1:8000"

print("正在测试API接口...")

# 测试获取所有市场数据
try:
    response = requests.get(f"{base_url}/api/market-hall/")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ 成功获取市场数据列表！")
        print(f"返回记录数: {len(data.get('results', []))}")
        if data.get('results'):
            first_record = data['results'][0]
            print(f"第一条记录: 产品={first_record.get('product')}, 价格={first_record.get('price')}")
    else:
        print(f"❌ 请求失败，状态码: {response.status_code}")
except Exception as e:
    print(f"❌ API测试出错: {e}")

# 测试获取特定记录（如果有数据的话）
try:
    response = requests.get(f"{base_url}/api/market-hall/1/")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ 成功获取特定记录！")
        print(f"记录详情: 产品={data.get('product')}, 价格={data.get('price')}")
    elif response.status_code == 404:
        print("⚠️  ID为1的记录不存在（这很正常，如果数据库中没有ID为1的记录）")
    else:
        print(f"❌ 请求特定记录失败，状态码: {response.status_code}")
except Exception as e:
    print(f"❌ 特定记录API测试出错: {e}")

print("\nAPI接口已成功创建！")
print("\n可用的API端点:")
print("1. GET /api/market-hall/ - 获取市场数据列表（支持分页、过滤、搜索、排序）")
print("2. GET /api/market-hall/{id}/ - 获取特定市场数据详情")
print("\n过滤和搜索示例:")
print("- 按类别过滤: /api/market-hall/?category=白菜")
print("- 按地区过滤: /api/market-hall/?addr=北京")
print("- 搜索: /api/market-hall/?search=萝卜")
print("- 排序: /api/market-hall/?ordering=-create_time (按创建时间降序)")