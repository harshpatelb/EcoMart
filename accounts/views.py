# accounts/views.py - UPDATED FINAL VERSION
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.db.models import Q
from .forms import EcoUserCreationForm, SellerRequestForm
from .models import SellerRequest, EcoUser


def register_view(request):
    if request.method == 'POST':
        form = EcoUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"🎉 Welcome to EcoShop, {user.username}!")
            return redirect('home')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = EcoUserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """
    Updated Logic:
    - Sellers can log in with the same username/password used during application.
    - If seller request is pending → redirect to status page.
    - If seller request approved → redirect to seller dashboard.
    - If customer → redirect to customer dashboard.
    """
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            messages.success(request, f"👋 Welcome back, {user.username}!")

            # ADMIN LOGIN
            if user.is_admin():
                return redirect('admin_dashboard')

            # SELLER LOGIN
            try:
                sr = user.sellerrequest

                if sr.is_approved():
                    return redirect('seller_dashboard')
                else:
                    return redirect('seller_request_status')
            except SellerRequest.DoesNotExist:
                # Not yet applied
                return redirect('seller_request')

            # CUSTOMER LOGIN
            return redirect('customer_dashboard')

        messages.error(request, "❌ Invalid username or password.")

    return render(request, 'accounts/login.html')


@login_required
def seller_request_view(request):
    """Submit seller request"""

    # If already has request -> redirect
    try:
        sr = SellerRequest.objects.get(user=request.user)

        if sr.is_pending():
            messages.info(request, "⏳ Your seller request is pending.")
            return redirect('seller_request_status')

        if sr.is_approved():
            messages.success(request, "🎉 Your seller account is approved!")
            return redirect('seller_dashboard')

        # If rejected: allow a new application
    except SellerRequest.DoesNotExist:
        pass

    if request.method == 'POST':
        form = SellerRequestForm(request.POST, request.FILES)
        if form.is_valid():

            # Remove old rejected requests
            SellerRequest.objects.filter(user=request.user, status='rejected').delete()

            seller_request = form.save(commit=False)
            seller_request.user = request.user
            seller_request.status = 'pending'
            seller_request.save()

            messages.success(request, "📨 Seller request submitted! We'll review it soon.")
            return redirect('seller_request_status')

    else:
        form = SellerRequestForm()

    return render(request, 'accounts/seller_request.html', {'form': form})


@login_required
def seller_request_status(request):
    """Seller views their request status"""
    try:
        seller_request = SellerRequest.objects.get(user=request.user)
    except SellerRequest.DoesNotExist:
        seller_request = None

    return render(request, 'accounts/seller_request_status.html', {
        'seller_request': seller_request
    })


@login_required
def manage_seller_requests(request):
    """Admin view to manage all seller requests"""
    if not request.user.is_admin():
        messages.error(request, "❌ Access denied.")
        return redirect('home')

    status_filter = request.GET.get('status', 'pending')

    all_requests = SellerRequest.objects.select_related('user').all()

    if status_filter != "all":
        filtered = all_requests.filter(status=status_filter)
    else:
        filtered = all_requests

    context = {
        'requests': filtered,
        'pending_count': all_requests.filter(status='pending').count(),
        'approved_count': all_requests.filter(status='approved').count(),
        'rejected_count': all_requests.filter(status='rejected').count(),
    }
    return render(request, 'accounts/manage_seller_requests.html', context)


@login_required
def seller_request_detail(request, request_id):
    if not request.user.is_admin():
        messages.error(request, "❌ Access denied.")
        return redirect('home')

    seller_request = get_object_or_404(SellerRequest, id=request_id)
    return render(request, 'accounts/seller_request_detail.html', {
        'seller_request': seller_request
    })


@login_required
def approve_seller_request(request, request_id):
    if not request.user.is_admin():
        messages.error(request, "❌ Access denied.")
        return redirect('home')

    sr = get_object_or_404(SellerRequest, id=request_id)

    if request.method == "POST":
        sr.approve(request.user)
        admin_notes = request.POST.get("admin_notes", "")

        if admin_notes:
            sr.admin_notes = admin_notes
            sr.save()

        messages.success(request, "✔ Seller approved successfully!")
        return redirect('manage_seller_requests')

    return render(request, 'accounts/approve_seller.html', {"seller_request": sr})


@login_required
def reject_seller_request(request, request_id):
    if not request.user.is_admin():
        messages.error(request, "❌ Access denied.")
        return redirect('home')

    sr = get_object_or_404(SellerRequest, id=request_id)

    if request.method == "POST":
        reason = request.POST.get("reason", "Did not meet requirements")
        sr.reject(request.user, reason)
        messages.success(request, "❌ Seller request rejected.")
        return redirect('manage_seller_requests')

    return render(request, 'accounts/reject_seller.html', {"seller_request": sr})
