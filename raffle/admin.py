from django.contrib import admin
from .models import Prize, RaffleEvent, RaffleRecord


@admin.register(Prize)
class PrizeAdmin(admin.ModelAdmin):
    list_display = ['name', 'prize_type', 'quantity', 'created_at']
    list_filter = ['prize_type', 'created_at']
    search_fields = ['name']


@admin.register(RaffleEvent)
class RaffleEventAdmin(admin.ModelAdmin):
    list_display = ['name', 'start_time', 'end_time', 'is_active', 'created_at']
    list_filter = ['is_active', 'start_time', 'end_time']
    search_fields = ['name', 'description']
    date_hierarchy = 'created_at'


@admin.register(RaffleRecord)
class RaffleRecordAdmin(admin.ModelAdmin):
    list_display = ['participant_name', 'prize', 'event', 'drawn_at', 'ip_address']
    list_filter = ['prize__name', 'event', 'drawn_at']
    search_fields = ['participant_name', 'ip_address']
    date_hierarchy = 'drawn_at'