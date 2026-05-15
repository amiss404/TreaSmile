from django.db import models
from django.utils import timezone


class Prize(models.Model):
    """奖品类"""
    PRIZE_TYPES = [
        ('cup', '水杯'),
        ('tissue', '抽纸'),
        ('keyboard', '键盘'),
        ('thank_you', '谢谢参与'),
    ]

    name = models.CharField(max_length=50, verbose_name='奖品名称')
    prize_type = models.CharField(max_length=20, choices=PRIZE_TYPES, verbose_name='奖品类型')
    quantity = models.IntegerField(default=0, verbose_name='数量')
    level = models.IntegerField(default=8, verbose_name='奖项等级', help_text='1-一等奖, 2-二等奖...8-谢谢参与')
    created_at = models.DateTimeField(default=timezone.now, verbose_name='创建时间')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = '奖品'
        verbose_name_plural = '奖品'


class RaffleEvent(models.Model):
    """抽奖活动"""
    name = models.CharField(max_length=100, verbose_name='活动名称')
    description = models.TextField(blank=True, verbose_name='活动描述')
    start_time = models.DateTimeField(verbose_name='开始时间')
    end_time = models.DateTimeField(verbose_name='结束时间')
    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    created_at = models.DateTimeField(default=timezone.now, verbose_name='创建时间')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = '抽奖活动'
        verbose_name_plural = '抽奖活动'


class RaffleRecord(models.Model):
    """抽奖记录"""
    event = models.ForeignKey(RaffleEvent, on_delete=models.CASCADE, verbose_name='抽奖活动')
    prize = models.ForeignKey(Prize, on_delete=models.CASCADE, verbose_name='获得奖品')
    participant_name = models.CharField(max_length=100, verbose_name='参与者姓名')
    drawn_at = models.DateTimeField(default=timezone.now, verbose_name='抽奖时间')
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name='IP地址')

    def save(self, *args, **kwargs):
        if not self.drawn_at:
            self.drawn_at = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.participant_name} - {self.prize.name}'

    class Meta:
        verbose_name = '抽奖记录'
        verbose_name_plural = '抽奖记录'