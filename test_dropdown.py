import requests

# 访问抽奖页面
response = requests.get('http://127.0.0.1:8000/raffle/')
print(f"状态码: {response.status_code}")

# 简单检查HTML中是否包含活动选项
html_content = response.text

# 查找option标签
import re
options = re.findall(r'<option value="(\d+)">(.*?)</option>', html_content)

if options:
    print(f"\n找到 {len(options)} 个活动选项：")
    for value, name in options:
        print(f"  - ID: {value}, 名称: {name.strip()}")
else:
    print("\n未找到活动选项！")
    
# 检查是否有select标签
if 'id="eventId"' in html_content:
    print("\n✅ 活动下拉框已存在")
else:
    print("\n❌ 未找到活动下拉框")
