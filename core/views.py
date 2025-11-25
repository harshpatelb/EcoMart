# core/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from products.models import Product
from accounts.models import SellerRequest  # Add this import
import random

def home(request):
    """Home page that shows landing page for non-authenticated users, redirects authenticated users"""
    if request.user.is_authenticated:
        if request.user.is_seller():
            return redirect('seller_dashboard')
        elif request.user.is_admin():
            return redirect('admin_dashboard')
        else:
            return redirect('customer_dashboard')
    else:
        # Show the beautiful landing page for non-authenticated users
        # FIX: Use the correct template path
        return render(request, 'core/home.html')  # This points to core/templates/core/home.html


@login_required
def customer_dashboard(request):
    if not request.user.is_customer():
        messages.error(request, "Access denied.")
        return redirect('product_list')

    context = {
        'eco_points': request.user.eco_points,
        'carbon_saved': request.user.carbon_saved,
        'recent_orders': [],
    }
    return render(request, 'core/customer_dashboard.html', context)


@login_required
def seller_dashboard(request):
    if not request.user.is_seller():
        messages.error(request, "Access denied. Seller account required.")
        return redirect('product_list')

    # Check if user is approved seller
    seller_request = SellerRequest.objects.filter(user=request.user).first()

    if not seller_request or not seller_request.is_approved():
        messages.error(request, "You need an approved seller account to access this page.")
        return redirect('seller_request_status')

    products = Product.objects.filter(seller=request.user)
    total_products = products.count()
    total_sales = random.randint(5, 50)

    context = {
        'products': products,
        'total_products': total_products,
        'total_sales': total_sales,
        'seller_request': seller_request,
    }
    return render(request, 'core/seller_dashboard.html', context)


@login_required
def admin_dashboard(request):
    if not request.user.is_admin():
        messages.error(request, "Access denied. Admin account required.")
        return redirect('product_list')

    # Admin dashboard stats
    total_users = request.user.__class__.objects.count()
    total_products = Product.objects.count()
    total_sellers = request.user.__class__.objects.filter(role='seller').count()

    context = {
        'total_users': total_users,
        'total_products': total_products,
        'total_sellers': total_sellers,
    }
    return render(request, 'core/admin_dashboard.html', context)