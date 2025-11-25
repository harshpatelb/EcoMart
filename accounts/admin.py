# accounts/admin.py - FIXED VERSION
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils import timezone  # ← ADDED THIS IMPORT
from .models import EcoUser, SellerRequest


@admin.register(EcoUser)
class EcoUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'eco_points', 'carbon_saved', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser')
    fieldsets = UserAdmin.fieldsets + (
        ('EcoShop Profile', {
            'fields': ('role', 'eco_points', 'carbon_saved', 'phone', 'avatar')
        }),
    )


@admin.register(SellerRequest)
class SellerRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'company_name', 'status', 'submitted_at', 'reviewed_at']
    list_filter = ['status', 'submitted_at']
    search_fields = ['user__username', 'company_name', 'business_description']
    readonly_fields = ['submitted_at', 'reviewed_at']
    actions = ['approve_requests', 'reject_requests']

    def approve_requests(self, request, queryset):
        for seller_request in queryset:
            seller_request.status = 'approved'
            seller_request.reviewed_by = request.user
            seller_request.reviewed_at = timezone.now()  # ← NOW THIS WILL WORK
            seller_request.save()

            # Update user role to seller
            user = seller_request.user
            user.role = 'seller'
            user.save()

        self.message_user(request, f"{queryset.count()} seller requests approved.")

    approve_requests.short_description = "Approve selected seller requests"

    def reject_requests(self, request, queryset):
        for seller_request in queryset:
            seller_request.status = 'rejected'
            seller_request.reviewed_by = request.user
            seller_request.reviewed_at = timezone.now()  # ← NOW THIS WILL WORK
            seller_request.save()

        self.message_user(request, f"{queryset.count()} seller requests rejected.")

    reject_requests.short_description = "Reject selected seller requests"