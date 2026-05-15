"""
API 使用示例
此文件展示了如何使用农产品市场数据API
"""

import requests
import json

class MarketHallAPIClient:
    """农产品市场数据API客户端"""
    
    def __init__(self, base_url="http://127.0.0.1:8000"):
        self.base_url = base_url
        self.api_base = f"{base_url}/api"
    
    def get_all_products(self, page=1, page_size=20):
        """获取所有产品数据"""
        url = f"{self.api_base}/market-hall/"
        params = {
            'page': page,
            'page_size': page_size
        }
        response = requests.get(url, params=params)
        return response.json()
    
    def get_product_by_id(self, product_id):
        """根据ID获取特定产品"""
        url = f"{self.api_base}/market-hall/{product_id}/"
        response = requests.get(url)
        return response.json()
    
    def search_products(self, keyword, page=1, page_size=20):
        """搜索产品"""
        url = f"{self.api_base}/market-hall/"
        params = {
            'search': keyword,
            'page': page,
            'page_size': page_size
        }
        response = requests.get(url, params=params)
        return response.json()
    
    def filter_by_category(self, category, page=1, page_size=20):
        """按类别过滤产品"""
        url = f"{self.api_base}/market-hall/"
        params = {
            'category': category,
            'page': page,
            'page_size': page_size
        }
        response = requests.get(url, params=params)
        return response.json()
    
    def filter_by_location(self, location, page=1, page_size=20):
        """按地点过滤产品"""
        url = f"{self.api_base}/market-hall/"
        params = {
            'addr': location,
            'page': page,
            'page_size': page_size
        }
        response = requests.get(url, params=params)
        return response.json()
    
    def get_products_sorted_by_price(self, ascending=True, page=1, page_size=20):
        """按价格排序获取产品"""
        url = f"{self.api_base}/market-hall/"
        order = 'price' if ascending else '-price'
        params = {
            'ordering': order,
            'page': page,
            'page_size': page_size
        }
        response = requests.get(url, params=params)
        return response.json()


def demo_api_usage():
    """演示API使用方法"""
    client = MarketHallAPIClient()
    
    print("=== 农产品市场数据API使用示例 ===\n")
    
    # 1. 获取前几条产品数据
    print("1. 获取前几条产品数据:")
    products = client.get_all_products(page=1, page_size=5)
    if 'results' in products:
        for product in products['results'][:3]:
            print(f"   - 产品: {product['product']}, 价格: {product['price']}, 类别: {product['category']}")
    print()
    
    # 2. 搜索特定产品
    print("2. 搜索包含'菜'的产品:")
    veggie_products = client.search_products('菜', page=1, page_size=5)
    if 'results' in veggie_products:
        for product in veggie_products['results']:
            print(f"   - 产品: {product['product']}, 价格: {product['price']}, 地址: {product['addr']}")
    print()
    
    # 3. 按类别过滤
    print("3. 获取蔬菜类产品:")
    vegetables = client.filter_by_category('蔬菜', page=1, page_size=5)
    if 'results' in vegetables:
        for product in vegetables['results']:
            print(f"   - 产品: {product['product']}, 价格: {product['price']}")
    print()
    
    # 4. 按地点过滤
    print("4. 获取北京地区的产品:")
    beijing_products = client.filter_by_location('北京', page=1, page_size=5)
    if 'results' in beijing_products:
        for product in beijing_products['results']:
            print(f"   - 产品: {product['product']}, 价格: {product['price']}, 类别: {product['category']}")
    print()
    
    # 5. 按价格排序
    print("5. 按价格从低到高排序:")
    low_to_high = client.get_products_sorted_by_price(ascending=True, page=1, page_size=5)
    if 'results' in low_to_high:
        for product in low_to_high['results']:
            print(f"   - 产品: {product['product']}, 价格: {product['price']}")
    print()
    
    # 6. 获取特定产品详情
    print("6. 获取第一个产品的详细信息:")
    if 'results' in products and len(products['results']) > 0:
        first_product_id = products['results'][0]['id']
        product_detail = client.get_product_by_id(first_product_id)
        print(f"   ID: {product_detail['id']}")
        print(f"   产品名称: {product_detail['product']}")
        print(f"   类别: {product_detail['category']}")
        print(f"   价格: {product_detail['price']}")
        print(f"   地址: {product_detail['addr']}")
        print(f"   发布时间: {product_detail['release_time']}")
        print(f"   创建时间: {product_detail['create_time']}")


if __name__ == "__main__":
    demo_api_usage()