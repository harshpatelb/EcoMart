from django.urls import path
from . import views

urlpatterns = [
    # Public product pages
    path('', views.product_list, name='product_list'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),

    # Seller product management
    path('seller/add/', views.add_product, name='add_product'),
    path('seller/edit/<int:product_id>/', views.edit_product, name='edit_product'),
    path('seller/delete/<int:product_id>/', views.delete_product, name='delete_product'),
]