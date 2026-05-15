import requests

session = requests.Session()

# 先访问页面以获取CSRF cookie
response = session.get('http://127.0.0.1:8000/raffle/')
print(f"GET /raffle/ - 状态码: {response.status_code}")
print(f"Cookies: {session.cookies.get_dict()}")

# 发送POST请求进行抽奖
headers = {
    'Content-Type': 'application/json',
    'X-CSRFToken': session.cookies.get('csrftoken', '')
}

data = {
    'participant_name': '测试用户',
    'event_id': '1'
}

response = session.post('http://127.0.0.1:8000/raffle/', json=data, headers=headers)
print(f"\nPOST /raffle/ - 状态码: {response.status_code}")
print(f"响应内容: {response.json()}")
