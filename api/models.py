from django.db import models

class MarketHallQuerySet(models.QuerySet):
    """
    自定义查询集，提供优化的查询方法
    """
    def by_category(self, category):
        """按类别筛选"""
        return self.filter(category__icontains=category)
    
    def by_addr(self, addr):
        """按地址筛选"""
        return self.filter(addr__icontains=addr)
    
    def by_product(self, product):
        """按产品筛选"""
        return self.filter(product__icontains=product)
    
    def recent(self, days=30):
        """获取最近N天的数据"""
        from django.utils import timezone
        from datetime import timedelta
        since = timezone.now() - timedelta(days=days)
        return self.filter(create_time__gte=since)
    
    def price_range(self, min_price=None, max_price=None):
        """按价格范围筛选"""
        qs = self
        if min_price is not None:
            qs = qs.filter(price__gte=min_price)
        if max_price is not None:
            qs = qs.filter(price__lte=max_price)
        return qs
    
    def with_prefetch_related(self):
        """预加载关联对象以优化查询"""
        return self.prefetch_related()
    
    def optimized(self):
        """应用常用的优化查询"""
        return self.select_related().prefetch_related()


class MarketHallManager(models.Manager):
    """
    自定义管理器，使用优化的查询集
    """
    def get_queryset(self):
        return MarketHallQuerySet(self.model, using=self._db)
    
    def by_category(self, category):
        return self.get_queryset().by_category(category)
    
    def by_addr(self, addr):
        return self.get_queryset().by_addr(addr)
    
    def by_product(self, product):
        return self.get_queryset().by_product(product)
    
    def recent(self, days=30):
        return self.get_queryset().recent(days)
    
    def price_range(self, min_price=None, max_price=None):
        return self.get_queryset().price_range(min_price, max_price)
    
    def with_prefetch_related(self):
        return self.get_queryset().with_prefetch_related()
    
    def optimized(self):
        return self.get_queryset().optimized()


class MarketHall(models.Model):
    """
    市场大厅数据模型，对应数据库中的 market_hall 表
    """
    id = models.IntegerField(primary_key=True)
    release_time = models.CharField(max_length=255, blank=True, null=True, verbose_name='发布时间', db_index=True)  # 改为CharField以匹配数据库实际类型
    category = models.CharField(max_length=255, blank=True, null=True, verbose_name='类别', db_index=True)  # 添加索引
    addr = models.CharField(max_length=255, blank=True, null=True, verbose_name='地址', db_index=True)  # 添加索引
    price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name='价格', db_index=True)  # 添加索引
    create_time = models.DateTimeField(blank=True, null=True, verbose_name='创建时间', db_index=True)  # 添加索引
    product = models.CharField(max_length=255, blank=True, null=True, verbose_name='产品', db_index=True)  # 添加索引

    # 使用自定义管理器
    objects = MarketHallManager()

    class Meta:
        db_table = 'market_hall'  # 指定数据库表名
        verbose_name = '市场大厅'
        verbose_name_plural = '市场大厅'
        managed = False  # 告诉Django不要管理这个表的创建/删除
        indexes = [
            models.Index(fields=['category', 'addr']),  # 复合索引
            models.Index(fields=['product', 'category']),
            models.Index(fields=['create_time', 'category']),
            models.Index(fields=['create_time', 'addr']),
        ]

    def __str__(self):
        return f"{self.product} - {self.price}"