from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
from .tasks import (
    train_price_prediction_model_task,
    batch_update_market_data_task,
    generate_price_trends_report_task,
    process_large_dataset_task,
    cleanup_old_records_task
)
from celery.result import AsyncResult
import logging

logger = logging.getLogger(__name__)

@extend_schema(
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'action': {'type': 'string', 'description': '要执行的操作'}
            }
        }
    },
    responses={
        200: {
            'type': 'object',
            'properties': {
                'task_id': {'type': 'string', 'description': '任务ID'},
                'status': {'type': 'string', 'description': '任务状态'},
                'message': {'type': 'string', 'description': '消息'}
            }
        }
    },
    description="提交异步任务"
)
@api_view(['POST'])
def submit_async_task(request):
    """
    提交异步任务
    """
    action = request.data.get('action')
    
    if not action:
        return Response(
            {'error': '缺少action参数'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    task_map = {
        'train_model': train_price_prediction_model_task,
        'batch_update': batch_update_market_data_task,
        'generate_report': generate_price_trends_report_task,
        'process_large_dataset': process_large_dataset_task,
        'cleanup_old_records': cleanup_old_records_task,
    }
    
    if action not in task_map:
        return Response(
            {'error': f'不支持的操作: {action}'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # 获取额外参数
    params = request.data.get('params', {})
    
    # 提交异步任务
    if action == 'process_large_dataset':
        # 特殊处理大数据集任务
        task = process_large_dataset_task.delay(params)
    elif action in ['generate_report']:
        # 处理报告生成任务
        category = params.get('category')
        addr = params.get('addr')
        product = params.get('product')
        task = generate_price_trends_report_task.delay(category, addr, product)
    else:
        # 其他任务
        task = task_map[action].delay()
    
    return Response({
        'task_id': task.id,
        'status': task.status,
        'message': f'{action} 任务已提交'
    })

@extend_schema(
    parameters=[
        OpenApiParameter(name='task_id', description='任务ID', required=True, type=str),
    ],
    responses={
        200: {
            'type': 'object',
            'properties': {
                'task_id': {'type': 'string', 'description': '任务ID'},
                'status': {'type': 'string', 'description': '任务状态'},
                'result': {'type': 'object', 'description': '任务结果'},
                'progress': {'type': 'object', 'description': '进度信息'}
            }
        }
    },
    description="获取任务状态"
)
@api_view(['GET'])
def get_task_status(request):
    """
    获取任务状态
    """
    task_id = request.query_params.get('task_id')
    
    if not task_id:
        return Response(
            {'error': '缺少task_id参数'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    task_result = AsyncResult(task_id)
    
    response_data = {
        'task_id': task_id,
        'status': task_result.status,
    }
    
    if task_result.ready():
        response_data['result'] = task_result.result
    else:
        # 检查是否有进度信息
        if hasattr(task_result, 'info') and isinstance(task_result.info, dict):
            response_data['progress'] = task_result.info
        else:
            response_data['progress'] = None
    
    return Response(response_data)

@extend_schema(
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'total_items': {'type': 'integer', 'description': '总项目数', 'default': 1000}
            }
        }
    },
    responses={
        200: {
            'type': 'object',
            'properties': {
                'task_id': {'type': 'string', 'description': '任务ID'},
                'status': {'type': 'string', 'description': '任务状态'},
                'message': {'type': 'string', 'description': '消息'}
            }
        }
    },
    description="处理大型数据集"
)
@api_view(['POST'])
def process_large_dataset_api(request):
    """
    处理大型数据集API
    """
    total_items = request.data.get('total_items', 1000)
    
    task = process_large_dataset_task.delay({'total_items': total_items})
    
    return Response({
        'task_id': task.id,
        'status': task.status,
        'message': '大数据集处理任务已提交',
        'estimated_items': total_items
    })