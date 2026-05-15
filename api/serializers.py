from rest_framework import serializers
from .models import MarketHall

class MarketHallSerializer(serializers.ModelSerializer):
    """
    优化的市场大厅数据序列化器
    """
    # 格式化日期时间字段
    release_time = serializers.SerializerMethodField()
    create_time = serializers.SerializerMethodField()
    
    class Meta:
        model = MarketHall
        fields = '__all__'
    
    def get_release_time(self, obj):
        """
        格式化发布时间为字符串，处理空值
        """
        if obj.release_time:
            # 如果是字符串类型，直接返回
            if isinstance(obj.release_time, str):
                return obj.release_time
            # 如果是datetime类型，则格式化
            else:
                return obj.release_time.strftime('%Y-%m-%d %H:%M:%S')
        return None
    
    def get_create_time(self, obj):
        """
        格式化创建时间为字符串，处理空值
        """
        if obj.create_time:
            # 如果是字符串类型，直接返回
            if isinstance(obj.create_time, str):
                return obj.create_time
            # 如果是datetime类型，则格式化
            else:
                return obj.create_time.strftime('%Y-%m-%d %H:%M:%S')
        return None

    def to_representation(self, instance):
        """
        优化数据表示，提高序列化性能
        """
        ret = super().to_representation(instance)
        
        # 确保价格字段是数字格式而不是字符串
        if ret.get('price'):
            try:
                ret['price'] = float(ret['price'])
            except (ValueError, TypeError):
                pass  # 如果转换失败，保持原值
        
        return ret