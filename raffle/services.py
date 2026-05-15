"""
抽奖服务层
抽取公共业务逻辑，提升代码复用性和可测试性
"""
from django.db import models
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import datetime
from .models import Prize, RaffleEvent, RaffleRecord
import random


class RaffleService:
    """抽奖业务服务"""

    PRIZE_WEIGHTS = {
        'thank_you': 50,
        'cup': 15,
        'tissue': 25,
        'keyboard': 10,
    }

    @classmethod
    def get_prize_weight(cls, prize_type: str) -> int:
        """获取奖品权重"""
        return cls.PRIZE_WEIGHTS.get(prize_type, 20)

    @classmethod
    def _select_prize(cls, event: RaffleEvent) -> Prize:
        """根据库存和权重选择奖品"""
        all_prizes = Prize.objects.all()

        if not all_prizes.exists():
            return cls._create_default_thank_you()

        available_prizes = []
        for prize in all_prizes:
            drawn_count = RaffleRecord.objects.filter(
                prize=prize,
                event=event
            ).count()

            if drawn_count < prize.quantity:
                weight = cls.get_prize_weight(prize.prize_type)
                available_prizes.append((prize, weight))

        if available_prizes:
            prizes, weights = zip(*available_prizes)
            return random.choices(prizes, weights=weights)[0]
        else:
            return cls._create_default_thank_you()

    @classmethod
    def _create_default_thank_you(cls) -> Prize:
        """创建默认的"谢谢参与"奖品"""
        prize, _ = Prize.objects.get_or_create(
            name='谢谢参与',
            defaults={
                'prize_type': 'thank_you',
                'quantity': 1000,
                'level': 8
            }
        )
        return prize

    @classmethod
    def draw_single(cls, event_id: int, participant_name: str, ip_address: str = '') -> dict:
        """执行单次抽奖"""
        try:
            event = RaffleEvent.objects.get(id=event_id, is_active=True)
        except RaffleEvent.DoesNotExist:
            return {
                'success': False,
                'message': '抽奖活动不存在或已结束'
            }

        selected_prize = cls._select_prize(event)

        RaffleRecord.objects.create(
            event=event,
            prize=selected_prize,
            participant_name=participant_name,
            ip_address=ip_address
        )

        is_thank_you = selected_prize.prize_type == 'thank_you'
        return {
            'success': True,
            'participant_name': participant_name,
            'prize_name': selected_prize.name,
            'prize_type': selected_prize.prize_type,
            'prize_level': selected_prize.level,
            'message': f'恭喜 {participant_name} 抽中了 {selected_prize.name}！'
                       if not is_thank_you else f'{participant_name}，谢谢参与！'
        }

    @classmethod
    def draw_multiple(cls, event_id: int, participant_name: str, rounds: int, ip_address: str = '') -> dict:
        """执行多轮抽奖"""
        rounds = min(rounds, 10)

        try:
            event = RaffleEvent.objects.get(id=event_id, is_active=True)
        except RaffleEvent.DoesNotExist:
            return {
                'success': False,
                'message': '抽奖活动不存在或已结束'
            }

        results = []
        for i in range(rounds):
            selected_prize = cls._select_prize(event)

            RaffleRecord.objects.create(
                event=event,
                prize=selected_prize,
                participant_name=f"{participant_name}(第{i+1}轮)",
                ip_address=ip_address
            )

            is_thank_you = selected_prize.prize_type == 'thank_you'
            results.append({
                'round': i + 1,
                'participant_name': f"{participant_name}(第{i+1}轮)",
                'prize_name': selected_prize.name,
                'prize_type': selected_prize.prize_type,
                'prize_level': selected_prize.level,
                'message': f'第{i+1}轮: {participant_name} 抽中了 {selected_prize.name}！'
                           if not is_thank_you else f'第{i+1}轮: {participant_name}，谢谢参与！'
            })

        return {
            'success': True,
            'participant_name': participant_name,
            'results': results
        }

    @classmethod
    def get_history(cls, page: int = 1, page_size: int = 10) -> dict:
        """
        获取抽奖历史记录（分页）
        :param page: 页码（从1开始）
        :param page_size: 每页数量
        :return: 包含历史记录和分页信息的字典
        """
        if page < 1:
            page = 1
        if page_size < 1 or page_size > 100:
            page_size = 10

        total_count = RaffleRecord.objects.count()
        total_pages = (total_count + page_size - 1) // page_size if total_count > 0 else 1

        if page > total_pages:
            page = total_pages

        offset = (page - 1) * page_size
        records = RaffleRecord.objects.select_related('prize', 'event')\
                                      .order_by('-drawn_at')[offset:offset + page_size]

        def format_time(dt):
            if dt is None:
                return timezone.now().strftime('%Y-%m-%d %H:%M:%S')
            if timezone.is_aware(dt):
                dt = timezone.localtime(dt)
            return dt.strftime('%Y-%m-%d %H:%M:%S')

        return {
            'records': [{
                'id': record.id,
                'participant_name': record.participant_name,
                'prize_name': record.prize.name,
                'prize_type': record.prize.prize_type,
                'prize_level': record.prize.level,
                'event_name': record.event.name,
                'drawn_at': format_time(record.drawn_at)
            } for record in records],
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total_count': total_count,
                'total_pages': total_pages,
                'has_next': page < total_pages,
                'has_prev': page > 1,
                'start_index': offset + 1 if total_count > 0 else 0,
                'end_index': min(offset + page_size, total_count)
            }
        }

    @classmethod
    def initialize_default_data(cls):
        """初始化默认数据（活动和奖品）"""
        default_event, _ = RaffleEvent.objects.get_or_create(
            id=1,
            defaults={
                'name': '默认抽奖活动',
                'description': '系统默认创建的抽奖活动',
                'start_time': datetime.now(),
                'end_time': datetime.now().replace(year=datetime.now().year + 1),
                'is_active': True
            }
        )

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

        return default_event