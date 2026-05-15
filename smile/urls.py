"""
URL configuration for smile project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from . import views

def home(request):
    return redirect('raffle:raffle')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('test/', views.test_post, name='test_post'),
    path('api/', include(('api.urls', 'api'), namespace='api')),
    path('raffle/', include(('raffle.urls', 'raffle'), namespace='raffle')),
    # 主页重定向到抽奖页面
    path('', home, name='home'),
    # API文档
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]