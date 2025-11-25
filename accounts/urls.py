# accounts/urls.py - UPDATED FINAL VERSION
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # USER AUTH
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),

    # SELLER ROUTES
    path('seller/request/', views.seller_request_view, name='seller_request'),
    path('seller/request/status/', views.seller_request_status, name='seller_request_status'),

    # ADMIN MANAGEMENT OF SELLERS
    path('admin/seller-requests/', views.manage_seller_requests, name='manage_seller_requests'),
    path('admin/seller-requests/<int:request_id>/', views.seller_request_detail, name='seller_request_detail'),
    path('admin/seller-requests/<int:request_id>/approve/', views.approve_seller_request, name='approve_seller_request'),
    path('admin/seller-requests/<int:request_id>/reject/', views.reject_seller_request, name='reject_seller_request'),
]
