from django.db import models
from django.conf import settings


class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='fas fa-leaf')

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Product(models.Model):
    # Basic Info
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='products')
    title = models.CharField(max_length=100)
    description = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)

    # Pricing & Inventory
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)  # ← ADDED

    # Media
    image = models.ImageField(upload_to='products/', null=True, blank=True)

    # Eco Certifications
    eco_verified = models.BooleanField(default=False)
    eco_score = models.FloatField(default=0)
    carbon_footprint_saved = models.FloatField(default=0.0)  # kg of CO2

    # Eco Features (Boolean flags)
    is_organic = models.BooleanField(default=False)
    is_recycled = models.BooleanField(default=False)
    is_biodegradable = models.BooleanField(default=False)
    is_fair_trade = models.BooleanField(default=False)  # ← ADDED (used in form)

    # Rewards
    eco_points = models.IntegerField(default=50)  # ← ADDED (points customers earn)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def is_in_stock(self):
        """Check if product is available"""
        return self.stock > 0

    def calculate_eco_score(self):
        """Auto-calculate eco score based on features"""
        score = 5.0  # Base score
        if self.is_organic:
            score += 1.5
        if self.is_recycled:
            score += 1.5
        if self.is_biodegradable:
            score += 1.0
        if self.is_fair_trade:
            score += 1.0
        return min(round(score, 1), 10.0)

    def calculate_carbon_saved(self):
        """Auto-calculate carbon savings"""
        carbon = 0.5  # Base savings
        if self.is_organic:
            carbon += 0.3
        if self.is_recycled:
            carbon += 0.4
        if self.is_biodegradable:
            carbon += 0.2
        return round(carbon, 1)

    def save(self, *args, **kwargs):
        """Auto-calculate scores on save if not set"""
        if not self.eco_score:
            self.eco_score = self.calculate_eco_score()
        if not self.carbon_footprint_saved:
            self.carbon_footprint_saved = self.calculate_carbon_saved()
        super().save(*args, **kwargs)