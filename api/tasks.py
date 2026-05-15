from celery import shared_task
from django.core.management import call_command
from api.models import MarketHall
from api.price_predictor import predictor
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

@shared_task(bind=True)
def train_price_prediction_model_task(self):
    """
    异步训练价格预测模型任务
    """
    logger.info("开始异步训练价格预测模型")
    try:
        result = predictor.train()
        logger.info(f"价格预测模型训练完成: {result}")
        return result
    except Exception as exc:
        logger.error(f"价格预测模型训练失败: {exc}")
        # 重试任务（最多重试3次）
        raise self.retry(exc=exc, countdown=60, max_retries=3)

@shared_task
def batch_update_market_data_task():
    """
    批量更新市场数据任务
    """
    logger.info("开始批量更新市场数据")
    try:
        # 这里可以实现从外部数据源批量更新市场数据的逻辑
        # 例如：从爬虫结果、外部API或其他数据源更新数据
        updated_count = 0  # 实际业务中替换为真正的更新逻辑
        
        # 示例：更新过期的数据
        outdated_records = MarketHall.objects.filter(
            create_time__lt=timezone.now() - timedelta(hours=24)
        )
        
        for record in outdated_records:
            # 在实际应用中，这里会调用数据更新逻辑
            updated_count += 1
            
        logger.info(f"批量更新完成，共更新 {updated_count} 条记录")
        return {'updated_count': updated_count}
    except Exception as e:
        logger.error(f"批量更新市场数据失败: {e}")
        return {'error': str(e)}

@shared_task
def generate_price_trends_report_task(category=None, addr=None, product=None):
    """
    生成价格趋势报告任务
    """
    logger.info(f"开始生成价格趋势报告: category={category}, addr={addr}, product={product}")
    try:
        from django.db.models import Avg, Min, Max, Count
        from datetime import datetime
        
        queryset = MarketHall.objects.all()
        
        if category:
            queryset = queryset.filter(category=category)
        if addr:
            queryset = queryset.filter(addr=addr)
        if product:
            queryset = queryset.filter(product=product)
        
        # 计算统计数据
        stats = queryset.aggregate(
            avg_price=Avg('price'),
            min_price=Min('price'),
            max_price=Max('price'),
            total_records=Count('id')
        )
        
        # 获取最近的趋势数据
        recent_data = queryset.order_by('-create_time')[:50]
        
        report_data = {
            'stats': stats,
            'recent_data_count': recent_data.count(),
            'generated_at': timezone.now().isoformat()
        }
        
        logger.info(f"价格趋势报告生成完成: {report_data}")
        return report_data
    except Exception as e:
        logger.error(f"生成价格趋势报告失败: {e}")
        return {'error': str(e)}

@shared_task(bind=True)
def process_large_dataset_task(self, data_params):
    """
    处理大数据集任务
    """
    logger.info(f"开始处理大数据集: {data_params}")
    try:
        # 模拟处理大量数据
        # 在实际应用中，这里会处理复杂的数据分析任务
        total_items = data_params.get('total_items', 1000)
        
        # 模拟进度更新
        for i in range(0, total_items, 100):
            progress = int((i / total_items) * 100)
            self.update_state(
                state='PROGRESS',
                meta={'current': i, 'total': total_items, 'progress': progress}
            )
            
        result = {
            'status': 'completed',
            'processed_items': total_items,
            'timestamp': timezone.now().isoformat()
        }
        
        logger.info(f"大数据集处理完成: {result}")
        return result
    except Exception as e:
        logger.error(f"处理大数据集失败: {e}")
        return {'error': str(e)}

@shared_task
def cleanup_old_records_task():
    """
    清理旧记录任务
    """
    logger.info("开始清理旧记录")
    try:
        # 删除30天前的记录（根据需求调整）
        cutoff_date = timezone.now() - timedelta(days=30)
        deleted_count, _ = MarketHall.objects.filter(
            create_time__lt=cutoff_date
        ).delete()
        
        logger.info(f"清理完成，删除了 {deleted_count} 条旧记录")
        return {'deleted_count': deleted_count}
    except Exception as e:
        logger.error(f"清理旧记录失败: {e}")
        return {'error': str(e)}