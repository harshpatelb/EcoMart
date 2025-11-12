# products/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('seller/', views.seller_dashboard, name='seller_dashboard'),
    path('seller/add/', views.add_product, name='add_product'),
]
