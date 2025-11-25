# core/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # This handles the root URL
    path('core/', views.home, name='home_alt'),  # Keep this as alternative
    path('dashboard/customer/', views.customer_dashboard, name='customer_dashboard'),
    path('dashboard/seller/', views.seller_dashboard, name='seller_dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
]