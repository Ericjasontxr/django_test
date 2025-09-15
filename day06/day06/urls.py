"""
URL configuration for day06 project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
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

# from django.contrib import admin
from django.urls import path
from web1.views import app01,app02
from rest_framework import routers

routers = routers.DefaultRouter()
routers.register(r'order', app02.OrderViewSet, basename='订单')
routers.register(r'admin', app02.AdminViewSet, basename='管理员')
routers.register(r'customer', app02.CustomerViewSet, basename='客户')
routers.register(r'level', app02.LevelViewSet, basename='级别')
routers.register(r'price', app02.PricePolicyViewSet, basename='价格策略')
routers.register(r'transaction', app02.TransactionRecordViewSet, basename='交易记录')

urlpatterns = [
    # path("admin/", admin.site.urls),
    path("login/", app01.login, name="login"),
    path("sms/login/", app01.sms_login, name="sms_login"),
]
urlpatterns += routers.urls
