from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt
from datetime import datetime
from .models import Prize, RaffleEvent
from .services import RaffleService


@csrf_exempt
def raffle_view(request):
    """抽奖视图"""
    if request.method == 'GET':
        return raffle_get(request)
    elif request.method == 'POST':
        return raffle_post(request)
    else:
        return JsonResponse({'success': False, 'message': '请求方法错误'})


def raffle_get(request):
    """获取抽奖页面"""
    # 创建默认抽奖活动（如果不存在）
    default_event, created = RaffleEvent.objects.get_or_create(
        id=1,
        defaults={
            'name': '默认抽奖活动',
            'description': '系统默认创建的抽奖活动',
            'start_time': datetime.now(),
            'end_time': datetime.now().replace(year=datetime.now().year + 1),
            'is_active': True
        }
    )

    # 创建默认奖品（如果不存在）
    default_prizes = [
        {'name': '一等奖', 'prize_type': 'keyboard', 'quantity': 5, 'level': 1},
        {'name': '二等奖', 'prize_type': 'cup', 'quantity': 10, 'level': 2},
        {'name': '三等奖', 'prize_type': 'tissue', 'quantity': 20, 'level': 3},
        {'name': '谢谢参与', 'prize_type': 'thank_you', 'quantity': 1000, 'level': 8},
    ]

    for prize_data in default_prizes:
        Prize.objects.get_or_create(
            name=prize_data['name'],
            defaults=prize_data
        )

    events = RaffleEvent.objects.filter(is_active=True)
    prizes = Prize.objects.all()

    context = {
        'events': events,
        'prizes': prizes,
    }
    return render(request, 'raffle/index.html', context)


def raffle_post(request):
    """执行抽奖"""
    import json

    try:
        data = json.loads(request.body)
        participant_name = data.get('participant_name', '匿名用户')
        event_id = data.get('event_id')
        count = data.get('count', 1)

        ip_address = request.META.get('REMOTE_ADDR', '')

        if count > 1:
            result = RaffleService.draw_multiple(
                event_id=event_id,
                participant_name=participant_name,
                rounds=count,
                ip_address=ip_address
            )
        else:
            result = RaffleService.draw_single(
                event_id=event_id,
                participant_name=participant_name,
                ip_address=ip_address
            )

        return JsonResponse(result)

    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'message': '请求数据格式错误'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'抽奖失败: {str(e)}'})


def raffle_history_view(request):
    """抽奖历史视图（支持分页）"""
    page = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 10))
    result = RaffleService.get_history(page=page, page_size=page_size)
    return JsonResponse(result)


@csrf_exempt
def multi_raffle_view(request):
    """多轮抽奖视图（保留兼容旧API）"""
    import json

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            participant_name = data.get('participant_name', '匿名用户')
            event_id = data.get('event_id')
            rounds = int(data.get('rounds', 1))
            ip_address = request.META.get('REMOTE_ADDR', '')

            result = RaffleService.draw_multiple(
                event_id=event_id,
                participant_name=participant_name,
                rounds=rounds,
                ip_address=ip_address
            )

            return JsonResponse(result)

        except Exception as e:
            return JsonResponse({'success': False, 'message': f'多轮抽奖失败: {str(e)}'})

    return JsonResponse({'success': False, 'message': '请求方法错误'})