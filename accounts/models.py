from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('customer', 'Customer'),
        ('admin', 'Admin'),
        ('seller', 'Seller')
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')

    def is_seller(self):
        return self.role == 'seller'

    def is_admin(self):
        return self.role == 'admin'

    def is_customer(self):
        return self.role == 'customer'