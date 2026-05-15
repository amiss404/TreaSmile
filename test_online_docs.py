import requests

print("=== 测试在线API文档 ===\n")

base_url = "http://127.0.0.1:8000"

# 1. 测试API Schema是否可用
print("1. 测试API Schema (/api/schema/):")
try:
    response = requests.get(f"{base_url}/api/schema/")
    if response.status_code == 200:
        print("✅ API Schema 可用")
        print(f"   响应长度: {len(response.text)} 字符")
    else:
        print(f"❌ API Schema 不可用，状态码: {response.status_code}")
except Exception as e:
    print(f"❌ API Schema 请求失败: {e}")

print()

# 2. 测试Swagger UI是否可用
print("2. 测试Swagger UI (/api/docs/):")
try:
    response = requests.get(f"{base_url}/api/docs/")
    if response.status_code == 200:
        print("✅ Swagger UI 可用")
        print(f"   响应长度: {len(response.text)} 字符")
        print(f"   页面标题: {'Swagger UI' in response.text or 'Redoc' in response.text}")
    else:
        print(f"❌ Swagger UI 不可用，状态码: {response.status_code}")
except Exception as e:
    print(f"❌ Swagger UI 请求失败: {e}")

print()

# 3. 测试基础API端点
print("3. 测试基础API端点 (/api/market-hall/):")
try:
    response = requests.get(f"{base_url}/api/market-hall/")
    if response.status_code == 200:
        print("✅ 基础API端点可用")
        data = response.json()
        print(f"   返回记录数: {data.get('count', 0) if isinstance(data, dict) else 'Unknown'}")
    else:
        print(f"❌ 基础API端点不可用，状态码: {response.status_code}")
except Exception as e:
    print(f"❌ 基础API端点请求失败: {e}")

print()

# 4. 测试AI前缀API端点
print("4. 测试AI前缀API端点 (/api/ai/price-prediction/):")
try:
    # 发送OPTIONS请求以检查端点是否存在
    response = requests.options(f"{base_url}/api/ai/price-prediction/")
    if response.status_code in [200, 204, 405]:
        print("✅ AI前缀API端点存在")
        print(f"   允许的方法: {response.headers.get('Allow', 'Unknown')}")
    else:
        print(f"❌ AI前缀API端点不可用，状态码: {response.status_code}")
except Exception as e:
    print(f"❌ AI前缀API端点请求失败: {e}")

print("\n=== 在线API文档访问信息 ===")
print(f"📝 API文档: {base_url}/api/docs/")
print(f"📊 API Schema (JSON/YAML): {base_url}/api/schema/")
print("\n在浏览器中打开API文档链接即可查看交互式API文档。")
print("Swagger UI提供了美观的界面，可以在线测试API端点。")