from rest_framework import generics, filters, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
from django.core.cache import cache
from django.db.models import Q, Avg, Min, Max, Count
from datetime import datetime, timedelta
from decimal import Decimal
import logging

from .models import MarketHall
from .serializers import MarketHallSerializer
from .price_predictor import predictor

logger = logging.getLogger(__name__)


class MarketHallListView(generics.ListAPIView):
    """
    获取市场大厅数据列表
    支持搜索和过滤功能
    """
    serializer_class = MarketHallSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'addr']  # 支持按类别和地区过滤
    search_fields = ['product', 'category', 'addr']  # 支持全文搜索
    ordering_fields = ['create_time', 'price']  # 支持排序
    ordering = ['-create_time']  # 默认按创建时间倒序

    def get_queryset(self):
        """
        优化查询集，添加缓存和性能优化
        """
        # 从查询参数获取缓存键
        cache_key = f'markethall_list_{self.request.GET.urlencode()}'
        cached_data = cache.get(cache_key)
        
        if cached_data is not None:
            # 如果缓存存在，直接返回包含数据的QuerySet
            # 但我们需要重新查询数据库以避免缓存QuerySet对象的问题
            ids = [item['id'] for item in cached_data]
            return MarketHall.objects.filter(id__in=ids).order_by('-create_time')
        
        # 使用自定义管理器构建查询集
        queryset = MarketHall.objects.optimized().all()
        
        # 应用过滤条件
        category = self.request.query_params.get('category', None)
        addr = self.request.query_params.get('addr', None)
        
        if category:
            queryset = queryset.by_category(category)
        if addr:
            queryset = queryset.by_addr(addr)
        
        # 应用搜索
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(product__icontains=search) |
                Q(category__icontains=search) |
                Q(addr__icontains=search)
            )
        
        # 应用排序
        ordering = self.request.query_params.get('ordering', '-create_time')
        queryset = queryset.order_by(ordering)
        
        # 不缓存QuerySet对象，而是缓存序列化的数据
        # 为了简化，我们在这里不缓存原始QuerySet，而是依赖DRF的机制
        
        return queryset


class MarketHallDetailView(generics.RetrieveAPIView):
    """
    获取单个市场大厅数据详情
    """
    serializer_class = MarketHallSerializer
    lookup_field = 'id'

    def get_queryset(self):
        """
        优化查询集，使用select_related减少查询次数
        """
        return MarketHall.objects.select_related().prefetch_related().all()

    def get_object(self):
        """
        添加缓存机制以提高性能
        """
        obj_id = self.kwargs.get('id')
        cache_key = f'markethall_detail_{obj_id}'
        
        cached_obj = cache.get(cache_key)
        if cached_obj:
            return cached_obj
        
        obj = super().get_object()
        # 缓存对象5分钟
        cache.set(cache_key, obj, 300)
        return obj


@extend_schema(
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'category': {'type': 'string', 'description': '产品类别'},
                'addr': {'type': 'string', 'description': '地址'},
                'product': {'type': 'string', 'description': '产品名称'},
                'days_ahead': {'type': 'integer', 'description': '预测天数', 'default': 0}
            },
            'required': ['category', 'addr', 'product']
        }
    },
    responses={
        200: {
            'type': 'object',
            'properties': {
                'predicted_price': {'type': 'number', 'description': '预测价格'},
                'category': {'type': 'string', 'description': '产品类别'},
                'addr': {'type': 'string', 'description': '地址'},
                'product': {'type': 'string', 'description': '产品名称'},
                'days_ahead': {'type': 'integer', 'description': '预测天数'},
                'historical_prices': {
                    'type': 'array',
                    'items': {
                        'type': 'object',
                        'properties': {
                            'price': {'type': 'string', 'description': '价格'},
                            'date': {'type': 'string', 'description': '日期'},
                            'release_time': {'type': 'string', 'description': '发布时间'}
                        }
                    }
                },
                'message': {'type': 'string', 'description': '消息'}
            }
        },
        400: {'type': 'object', 'properties': {'error': {'type': 'string'}}},
        500: {'type': 'object', 'properties': {'error': {'type': 'string'}}}
    },
    description="预测农产品价格"
)
class PricePredictionView(APIView):
    """
    价格预测API视图
    """
    
    def post(self, request):
        """
        预测价格
        请求参数:
        - category: 产品类别
        - addr: 地址
        - product: 产品名称
        - days_ahead: 预测天数（可选，默认为0）
        """
        try:
            category = request.data.get('category')
            addr = request.data.get('addr')
            product = request.data.get('product')
            days_ahead = request.data.get('days_ahead', 0)
            
            if not all([category, addr, product]):
                return Response({
                    'error': '缺少必需参数: category, addr, product'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            try:
                days_ahead = int(days_ahead)
            except (ValueError, TypeError):
                return Response({
                    'error': 'days_ahead 必须是一个整数'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # 验证输入参数的合理性
            if days_ahead < 0 or days_ahead > 365:
                return Response({
                    'error': 'days_ahead 必须在 0-365 天范围内'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # 检查数据是否存在
            if not MarketHall.objects.filter(
                category=category, product=product, addr=addr
            ).exists():
                logger.warning(f"未找到匹配的数据: {category}, {product}, {addr}")
            
            # 尝试训练模型（仅在未训练时）
            if not predictor.is_trained:
                logger.info("模型未训练，开始训练...")
                train_result = predictor.train()
                if 'error' in train_result:
                    return Response({
                        'error': f'模型训练失败: {train_result["error"]}'
                    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                logger.info(f"模型训练完成: {train_result}")
            
            # 进行预测
            logger.info(f"开始预测: {category}, {addr}, {product}, {days_ahead}天")
            predicted_price = predictor.predict(
                category=category,
                addr=addr,
                product=product,
                days_ahead=days_ahead
            )
            
            # 获取历史价格数据作为参考（使用缓存）
            cache_key = f'history_{category}_{addr}_{product}'
            historical_data = cache.get(cache_key)
            
            if historical_data is None:
                historical_data = MarketHall.objects.filter(
                    category=category,
                    product=product,
                    addr=addr
                ).order_by('-create_time')[:5]
                # 缓存1小时
                cache.set(cache_key, historical_data, 3600)
            
            historical_prices = [
                {
                    'price': str(record.price) if record.price else '',
                    'date': record.create_time.strftime('%Y-%m-%d') if record.create_time else '',
                    'release_time': str(record.release_time) if record.release_time else ''
                }
                for record in historical_data
            ]
            
            response_data = {
                'predicted_price': round(predicted_price, 2),
                'category': category,
                'addr': addr,
                'product': product,
                'days_ahead': days_ahead,
                'historical_prices': historical_prices,
                'message': f'预测成功: {product} 在 {addr} 的 {category} 类别 {days_ahead} 天后的价格预计为 {round(predicted_price, 2)} 元'
            }
            
            logger.info(f"预测完成: {response_data['predicted_price']}元")
            return Response(response_data)
            
        except ValueError as ve:
            logger.error(f"数值错误: {str(ve)}")
            return Response({
                'error': f'数值处理错误: {str(ve)}'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"价格预测错误: {str(e)}", exc_info=True)
            return Response({
                'error': f'预测过程中出现错误: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    request=None,
    responses={
        200: {
            'type': 'object',
            'properties': {
                'success': {'type': 'boolean', 'description': '是否成功'},
                'message': {'type': 'string', 'description': '消息'},
                'metrics': {
                    'type': 'object',
                    'properties': {
                        'mse': {'type': 'number', 'description': '均方误差'},
                        'r2_score': {'type': 'number', 'description': 'R²分数'},
                        'train_samples': {'type': 'integer', 'description': '训练样本数'},
                        'test_samples': {'type': 'integer', 'description': '测试样本数'}
                    }
                }
            }
        },
        500: {'type': 'object', 'properties': {'success': {'type': 'boolean'}, 'error': {'type': 'string'}}}
    },
    description="训练价格预测模型"
)
class TrainModelView(APIView):
    """
    手动训练模型API视图
    """
    
    def post(self, request):
        """
        手动训练模型
        """
        try:
            result = predictor.train()
            
            if 'error' in result:
                return Response({
                    'success': False,
                    'error': result['error']
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            return Response({
                'success': True,
                'message': '模型训练成功',
                'metrics': result
            })
            
        except Exception as e:
            logger.error(f"模型训练错误: {str(e)}")
            return Response({
                'success': False,
                'error': f'训练过程中出现错误: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    parameters=[
        OpenApiParameter(name='category', description='产品类别', required=False, type=str),
        OpenApiParameter(name='addr', description='地址', required=False, type=str),
        OpenApiParameter(name='product', description='产品名称', required=False, type=str),
        OpenApiParameter(name='limit', description='返回记录数量限制', required=False, type=int, default=50),
    ],
    responses={
        200: {
            'type': 'object',
            'properties': {
                'trend_data': {
                    'type': 'array',
                    'items': {
                        'type': 'object',
                        'properties': {
                            'id': {'type': 'integer', 'description': 'ID'},
                            'price': {'type': 'string', 'description': '价格'},
                            'date': {'type': 'string', 'description': '日期'},
                            'release_time': {'type': 'string', 'description': '发布时间'},
                            'product': {'type': 'string', 'description': '产品名称'},
                            'category': {'type': 'string', 'description': '产品类别'},
                            'addr': {'type': 'string', 'description': '地址'}
                        }
                    }
                },
                'statistics': {
                    'type': 'object',
                    'properties': {
                        'average_price': {'type': 'number', 'description': '平均价格'},
                        'min_price': {'type': 'number', 'description': '最低价格'},
                        'max_price': {'type': 'number', 'description': '最高价格'},
                        'total_records': {'type': 'integer', 'description': '总记录数'}
                    }
                },
                'filters': {
                    'type': 'object',
                    'properties': {
                        'category': {'type': 'string', 'description': '产品类别'},
                        'addr': {'type': 'string', 'description': '地址'},
                        'product': {'type': 'string', 'description': '产品名称'}
                    }
                }
            }
        },
        400: {'type': 'object', 'properties': {'error': {'type': 'string'}}},
        500: {'type': 'object', 'properties': {'error': {'type': 'string'}}}
    },
    description="获取价格趋势数据"
)
class PriceTrendView(APIView):
    """
    价格趋势API视图
    """
    
    def get(self, request):
        """
        获取特定产品/类别/地址的价格趋势
        """
        try:
            category = request.GET.get('category')
            addr = request.GET.get('addr')
            product = request.GET.get('product')
            limit = request.GET.get('limit', 50)
            
            # 验证参数
            try:
                limit = int(limit)
                if limit <= 0 or limit > 1000:  # 设置合理的上限
                    return Response({
                        'error': 'limit 参数必须在 1-1000 范围内'
                    }, status=status.HTTP_400_BAD_REQUEST)
            except (ValueError, TypeError):
                return Response({
                    'error': 'limit 参数必须是有效的整数'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            if not any([category, addr, product]):
                return Response({
                    'error': '至少需要提供 category, addr, product 中的一个参数'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # 构建缓存键
            cache_key = f'pricetrend_{category or "none"}_{addr or "none"}_{product or "none"}_{limit}'
            cached_result = cache.get(cache_key)
            
            if cached_result:
                logger.info(f"从缓存返回价格趋势数据: {cache_key}")
                return Response(cached_result)
            
            # 查询符合条件的历史数据
            queryset = MarketHall.objects.select_related().prefetch_related().all()
            
            if category:
                queryset = queryset.filter(category__icontains=category)
            if addr:
                queryset = queryset.filter(addr__icontains=addr)
            if product:
                queryset = queryset.filter(product__icontains=product)
            
            # 按时间排序获取最近的数据
            records = queryset.order_by('-create_time')[:limit]
            
            trend_data = []
            prices = []
            
            for record in records:
                price_val = float(str(record.price))  # 确保价格是数字
                prices.append(price_val)
                
                trend_data.append({
                    'id': record.id,
                    'price': str(record.price) if record.price else '',
                    'date': record.create_time.strftime('%Y-%m-%d') if record.create_time else '',
                    'release_time': str(record.release_time) if record.release_time else '',
                    'product': record.product,
                    'category': record.category,
                    'addr': record.addr
                })
            
            # 计算统计信息
            if prices:
                avg_price = sum(prices) / len(prices)
                min_price = min(prices)
                max_price = max(prices)
            else:
                avg_price = min_price = max_price = 0
            
            result = {
                'trend_data': trend_data,
                'statistics': {
                    'average_price': round(avg_price, 2),
                    'min_price': round(min_price, 2),
                    'max_price': round(max_price, 2),
                    'total_records': len(trend_data)
                },
                'filters': {
                    'category': category,
                    'addr': addr,
                    'product': product
                }
            }
            
            # 缓存结果10分钟
            cache.set(cache_key, result, 600)
            
            return Response(result)
            
        except Exception as e:
            logger.error(f"价格趋势查询错误: {str(e)}", exc_info=True)
            return Response({
                'error': f'查询过程中出现错误: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)