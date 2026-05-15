from django.test import TestCase, Client
from django.urls import reverse
from api.models import MarketHall
from datetime import datetime
from decimal import Decimal


class MarketHallModelTest(TestCase):
    """MarketHall模型测试类"""
    
    def setUp(self):
        """测试前准备数据"""
        self.market_hall = MarketHall.objects.create(
            release_time="2024-01-01",
            category="蔬菜",
            addr="北京市朝阳区",
            price=Decimal('10.50'),
            create_time=datetime.now(),
            product="西红柿"
        )
    
    def test_market_hall_creation(self):
        """测试MarketHall对象创建"""
        self.assertEqual(self.market_hall.category, "蔬菜")
        self.assertEqual(self.market_hall.product, "西红柿")
        self.assertEqual(str(self.market_hall), "西红柿 - 10.50")
    
    def test_market_hall_fields(self):
        """测试MarketHall字段"""
        self.assertEqual(self.market_hall.release_time, "2024-01-01")
        self.assertEqual(self.market_hall.addr, "北京市朝阳区")
        self.assertEqual(self.market_hall.price, Decimal('10.50'))


class MarketHallAPITest(TestCase):
    """MarketHall API测试类"""
    
    def setUp(self):
        """测试前准备数据"""
        self.client = Client()
        # 创建一些测试数据
        MarketHall.objects.create(
            id=1,
            release_time="2024-01-01",
            category="蔬菜",
            addr="北京市朝阳区",
            price=Decimal('10.50'),
            create_time=datetime.now(),
            product="西红柿"
        )
        MarketHall.objects.create(
            id=2,
            release_time="2024-01-02",
            category="水果",
            addr="上海市浦东新区",
            price=Decimal('15.80'),
            create_time=datetime.now(),
            product="苹果"
        )
    
    def test_market_hall_list_view(self):
        """测试市场大厅列表API"""
        response = self.client.get(reverse('api:market-hall-list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '西红柿')
        self.assertContains(response, '苹果')
    
    def test_market_hall_detail_view(self):
        """测试市场大厅详情API"""
        response = self.client.get(reverse('api:market-hall-detail', kwargs={'id': 1}))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['product'], '西红柿')
    
    def test_market_hall_filter_by_category(self):
        """测试按类别过滤"""
        response = self.client.get(reverse('api:market-hall-list') + '?category=蔬菜')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        results = data.get('results', [])
        for item in results:
            self.assertEqual(item['category'], '蔬菜')
    
    def test_market_hall_filter_by_addr(self):
        """测试按地址过滤"""
        response = self.client.get(reverse('api:market-hall-list') + '?addr=北京市朝阳区')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        results = data.get('results', [])
        for item in results:
            self.assertEqual(item['addr'], '北京市朝阳区')
    
    def test_market_hall_search(self):
        """测试搜索功能"""
        response = self.client.get(reverse('api:market-hall-list') + '?search=西红')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        results = data.get('results', [])
        found_tomato = any(item['product'] == '西红柿' for item in results)
        self.assertTrue(found_tomato)
    
    def test_market_hall_ordering(self):
        """测试排序功能"""
        response = self.client.get(reverse('api:market-hall-list') + '?ordering=price')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        results = data.get('results', [])
        if len(results) > 1:
            prices = [item['price'] for item in results]
            self.assertEqual(prices, sorted(prices))