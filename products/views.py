from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Product, Category
from .forms import ProductForm
from accounts.models import SellerRequest


def home(request):
    """Homepage view with featured products"""
    # Fetch featured products: top 8 by eco_score
    featured_products = Product.objects.order_by('-eco_score')[:8]

    context = {
        'featured_products': featured_products,
    }
    return render(request, 'home.html', context)


def product_list(request):
    """Display all products with filtering"""
    categories = Category.objects.all()
    category_id = request.GET.get('category')
    search_query = request.GET.get('q', '')

    products = Product.objects.select_related('seller', 'category').all()

    # Filter by category
    if category_id:
        products = products.filter(category_id=category_id)

    # Search functionality
    if search_query:
        products = products.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )

    context = {
        'products': products,
        'categories': categories,
        'selected_category': category_id,
        'search_query': search_query,
    }
    return render(request, 'products/product_list.html', context)


def product_detail(request, product_id):
    """Display single product details"""
    product = get_object_or_404(
        Product.objects.select_related('seller', 'category'),
        id=product_id
    )

    # Get related products (same category)
    related_products = Product.objects.filter(
        category=product.category
    ).exclude(id=product.id)[:4]

    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'products/product_detail.html', context)


@login_required
def add_product(request):
    """Add new product - sellers only"""
    if not request.user.is_seller():
        messages.error(request, "Seller account required to add products.")
        return redirect('product_list')

    seller_request = SellerRequest.objects.filter(user=request.user).first()
    if not seller_request or not seller_request.is_approved():
        messages.error(request, "Your seller account must be approved first.")
        return redirect('seller_request_status')

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            if not product.eco_score:
                product.eco_score = product.calculate_eco_score()
            if not product.carbon_footprint_saved:
                product.carbon_footprint_saved = product.calculate_carbon_saved()
            product.save()
            messages.success(request, f"✅ Product '{product.title}' added successfully!")
            return redirect('seller_dashboard')
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = ProductForm()

    context = {
        'form': form,
        'categories': Category.objects.all(),
    }
    return render(request, 'products/add_product.html', context)


@login_required
def edit_product(request, product_id):
    """Edit existing product - seller/owner only"""
    product = get_object_or_404(Product, id=product_id)

    if product.seller != request.user:
        messages.error(request, "You can only edit your own products.")
        return redirect('product_list')

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save(commit=False)
            product.eco_score = product.calculate_eco_score()
            product.carbon_footprint_saved = product.calculate_carbon_saved()
            product.save()
            messages.success(request, f"✅ Product '{product.title}' updated successfully!")
            return redirect('seller_dashboard')
    else:
        form = ProductForm(instance=product)

    context = {
        'form': form,
        'product': product,
        'editing': True,
    }
    return render(request, 'products/add_product.html', context)


@login_required
def delete_product(request, product_id):
    """Delete product - seller/owner only"""
    product = get_object_or_404(Product, id=product_id)

    if product.seller != request.user:
        messages.error(request, "You can only delete your own products.")
        return redirect('product_list')

    if request.method == 'POST':
        product_title = product.title
        product.delete()
        messages.success(request, f"🗑️ Product '{product_title}' deleted successfully!")
        return redirect('seller_dashboard')

    return render(request, 'products/confirm_delete.html', {'product': product})
