from django.urls import path
from . import views
from . import concurrent_views

urlpatterns = [
    # 原有的基础数据接口
    path('market-hall/', views.MarketHallListView.as_view(), name='market-hall-list'),
    path('market-hall/<int:id>/', views.MarketHallDetailView.as_view(), name='market-hall-detail'),
    
    # AI生成的接口 - 使用 /ai/ 前缀
    path('ai/price-prediction/', views.PricePredictionView.as_view(), name='price-prediction'),
    path('ai/train-model/', views.TrainModelView.as_view(), name='train-model'),
    path('ai/price-trend/', views.PriceTrendView.as_view(), name='price-trend'),
    
    # 高并发处理接口 - 使用 /concurrent/ 前缀
    path('concurrent/submit-task/', concurrent_views.submit_async_task, name='submit-async-task'),
    path('concurrent/task-status/', concurrent_views.get_task_status, name='get-task-status'),
    path('concurrent/process-large-dataset/', concurrent_views.process_large_dataset_api, name='process-large-dataset'),
]