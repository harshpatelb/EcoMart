from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Product
from .forms import ProductForm

@login_required
def seller_dashboard(request):
    if request.user.role != 'seller':
        return redirect('home')

    products = Product.objects.filter(seller=request.user)
    return render(request, 'products/seller_dashboard.html', {'products': products})


@login_required
def add_product(request):
    if request.user.role != 'seller':
        return redirect('home')

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            return redirect('seller_dashboard')
    else:
        form = ProductForm()

    return render(request, 'products/add_product.html', {'form': form})
