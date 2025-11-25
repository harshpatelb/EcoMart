from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class EcoUser(AbstractUser):
    ROLE_CHOICES = [
        ('customer', 'Customer'),
        ('seller', 'Seller'),
        ('admin', 'Admin'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    eco_points = models.IntegerField(default=0)
    carbon_saved = models.FloatField(default=0.0)
    phone = models.CharField(max_length=15, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)

    def __str__(self):
        return f"{self.username} ({self.role})"

    def is_seller(self):
        """Check if user is seller AND has approved seller request"""
        if self.role != 'seller':
            return False
        # Check if they have an approved seller request
        try:
            return self.sellerrequest.is_approved()
        except:
            return False

    def is_customer(self):
        return self.role == 'customer'

    def is_admin(self):
        return self.role == 'admin' or self.is_superuser


class SellerRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    user = models.OneToOneField(EcoUser, on_delete=models.CASCADE)
    company_name = models.CharField(max_length=100)
    business_description = models.TextField()
    tax_id = models.CharField(max_length=50, blank=True)
    business_license = models.FileField(upload_to='business_licenses/', null=True, blank=True)
    website = models.URLField(blank=True)
    phone = models.CharField(max_length=15)
    address = models.TextField()

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(EcoUser, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='reviewed_requests')
    admin_notes = models.TextField(blank=True)

    # Notification tracking
    notification_sent = models.BooleanField(default=False)

    class Meta:
        ordering = ['-submitted_at']

    def __str__(self):
        return f"Seller Request - {self.user.username} ({self.status})"

    def is_approved(self):
        return self.status == 'approved'

    def is_pending(self):
        return self.status == 'pending'

    def is_rejected(self):
        return self.status == 'rejected'

    def approve(self, admin_user):
        """Approve the seller request"""
        self.status = 'approved'
        self.reviewed_by = admin_user
        self.reviewed_at = timezone.now()
        self.save()

        # Update user role to seller
        self.user.role = 'seller'
        self.user.save()

        return True

    def reject(self, admin_user, reason=""):
        """Reject the seller request"""
        self.status = 'rejected'
        self.reviewed_by = admin_user
        self.reviewed_at = timezone.now()
        if reason:
            self.admin_notes = reason
        self.save()

        # Keep user as customer
        self.user.role = 'customer'
        self.user.save()

        return True