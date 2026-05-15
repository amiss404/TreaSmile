import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"

def print_section(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def test_raffle_get():
    """测试获取抽奖页面"""
    print_section("测试1: GET /raffle/ (获取抽奖页面)")
    try:
        response = requests.get(f"{BASE_URL}/raffle/", timeout=10)
        print(f"状态码: {response.status_code}")
        print(f"响应长度: {len(response.text)} 字符")
        print(f"Content-Type: {response.headers.get('Content-Type', 'N/A')}")
        if response.status_code == 200:
            print("[PASS] GET 请求成功")
            return True
        else:
            print(f"[FAIL] GET 请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] 请求异常: {str(e)}")
        return False

def test_raffle_post():
    """测试执行抽奖"""
    print_section("测试2: POST /raffle/ (执行抽奖)")
    payload = {
        "participant_name": "测试用户",
        "event_id": 1,
        "count": 1
    }
    try:
        response = requests.post(
            f"{BASE_URL}/raffle/",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("[PASS] 抽奖请求成功")
                return True
            else:
                print(f"[WARN] 抽奖返回失败: {result.get('message')}")
                return False
        else:
            print(f"[FAIL] POST 请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] 请求异常: {str(e)}")
        return False

def test_raffle_multi():
    """测试多轮抽奖"""
    print_section("测试3: POST /raffle/multi/ (多轮抽奖)")
    payload = {
        "participant_name": "测试用户",
        "event_id": 1,
        "rounds": 3
    }
    try:
        response = requests.post(
            f"{BASE_URL}/raffle/multi/",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("[PASS] 多轮抽奖请求成功")
                return True
            else:
                print(f"[WARN] 多轮抽奖返回失败: {result.get('message')}")
                return False
        else:
            print(f"[FAIL] POST 请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] 请求异常: {str(e)}")
        return False

def test_raffle_history():
    """测试获取抽奖历史"""
    print_section("测试4: GET /raffle/history/ (获取抽奖历史)")
    try:
        response = requests.get(f"{BASE_URL}/raffle/history/", timeout=10)
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        if response.status_code == 200:
            print("[PASS] 获取历史记录成功")
            return True
        else:
            print(f"[FAIL] GET 请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] 请求异常: {str(e)}")
        return False

def test_api_market_hall():
    """测试市场数据列表接口"""
    print_section("测试5: GET /api/market-hall/ (市场数据列表)")
    try:
        response = requests.get(f"{BASE_URL}/api/market-hall/", timeout=10)
        print(f"状态码: {response.status_code}")
        data = response.json()
        print(f"总记录数: {data.get('count', 0)}")
        print(f"返回记录数: {len(data.get('results', []))}")
        if data.get('results'):
            print(f"第一条记录: {json.dumps(data['results'][0], ensure_ascii=False, indent=2)}")
        if response.status_code == 200:
            print("[PASS] 市场数据列表请求成功")
            return True
        else:
            print(f"[FAIL] GET 请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] 请求异常: {str(e)}")
        return False

def test_api_market_hall_detail():
    """测试市场数据详情接口"""
    print_section("测试6: GET /api/market-hall/1/ (市场数据详情)")
    try:
        response = requests.get(f"{BASE_URL}/api/market-hall/1/", timeout=10)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            print(f"响应内容: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
            print("[PASS] 市场数据详情请求成功")
            return True
        elif response.status_code == 404:
            print("[WARN] 记录不存在 (404)")
            return True
        else:
            print(f"[FAIL] GET 请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] 请求异常: {str(e)}")
        return False

def test_api_pagination():
    """测试分页功能"""
    print_section("测试7: GET /api/market-hall/?page=1&page_size=5 (分页)")
    try:
        response = requests.get(f"{BASE_URL}/api/market-hall/?page=1&page_size=5", timeout=10)
        print(f"状态码: {response.status_code}")
        data = response.json()
        print(f"总记录数: {data.get('count', 0)}")
        print(f"每页记录数: {len(data.get('results', []))}")
        print(f"下一页: {data.get('next', '无')}")
        print(f"上一页: {data.get('previous', '无')}")
        if response.status_code == 200:
            print("[PASS] 分页请求成功")
            return True
        else:
            print(f"[FAIL] GET 请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] 请求异常: {str(e)}")
        return False

def test_api_filter():
    """测试过滤功能"""
    print_section("测试8: GET /api/market-hall/?category=蔬菜 (过滤)")
    try:
        response = requests.get(f"{BASE_URL}/api/market-hall/?category=蔬菜", timeout=10)
        print(f"状态码: {response.status_code}")
        data = response.json()
        print(f"蔬菜类记录数: {data.get('count', 0)}")
        if response.status_code == 200:
            print("[PASS] 过滤请求成功")
            return True
        else:
            print(f"[FAIL] GET 请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] 请求异常: {str(e)}")
        return False

def test_error_handling():
    """测试错误处理"""
    print_section("测试9: 错误处理测试")

    print("\n9.1 测试无效JSON格式...")
    try:
        response = requests.post(
            f"{BASE_URL}/raffle/",
            data="not valid json",
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
    except Exception as e:
        print(f"异常: {str(e)}")

    print("\n9.2 测试缺少必需字段...")
    try:
        response = requests.post(
            f"{BASE_URL}/raffle/",
            json={"participant_name": "测试"},
            timeout=10
        )
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"响应: {result}")
    except Exception as e:
        print(f"异常: {str(e)}")

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  API 接口测试开始")
    print("=" * 60)

    results = {
        "raffle_get": test_raffle_get(),
        "raffle_post": test_raffle_post(),
        "raffle_multi": test_raffle_multi(),
        "raffle_history": test_raffle_history(),
        "api_market_hall": test_api_market_hall(),
        "api_market_hall_detail": test_api_market_hall_detail(),
        "api_pagination": test_api_pagination(),
        "api_filter": test_api_filter(),
    }

    print_section("测试结果汇总")
    passed = sum(results.values())
    total = len(results)
    print(f"通过: {passed}/{total}")
    for test_name, result in results.items():
        status = "[PASS]" if result else "[FAIL]"
        print(f"  {test_name}: {status}")

    test_error_handling()

    print("\n" + "=" * 60)
    print("  所有测试完成")
    print("=" * 60)