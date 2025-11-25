from django import forms
from .models import Product, Category


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'title', 'description', 'category', 'price', 'stock', 'image',
            'is_organic', 'is_recycled', 'is_biodegradable', 'is_fair_trade',
            'carbon_footprint_saved', 'eco_points'
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'e.g., Bamboo Toothbrush Set',
                'required': True
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-textarea',
                'placeholder': 'Describe your product, its benefits, and eco-friendly features...',
                'rows': 4,
                'required': True
            }),
            'category': forms.Select(attrs={
                'class': 'form-select',
                'required': True
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-input',
                'placeholder': '29.99',
                'step': '0.01',
                'required': True
            }),
            'stock': forms.NumberInput(attrs={
                'class': 'form-input',
                'placeholder': '100',
                'required': True
            }),
            'carbon_footprint_saved': forms.NumberInput(attrs={
                'class': 'form-input',
                'placeholder': 'e.g., 2.5',
                'step': '0.1'
            }),
            'eco_points': forms.NumberInput(attrs={
                'class': 'form-input',
                'placeholder': '50'
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-input',
                'accept': 'image/*'
            }),
        }

        labels = {
            'title': 'Product Name',
            'description': 'Description',
            'category': 'Category',
            'price': 'Price ($)',
            'stock': 'Stock Quantity',
            'carbon_footprint_saved': 'CO₂ Saved (kg)',
            'eco_points': 'Eco Points Value',
            'is_organic': 'Organic',
            'is_recycled': 'Recycled',
            'is_biodegradable': 'Biodegradable',
            'is_fair_trade': 'Fair Trade',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set default values if creating new product
        if not self.instance.pk:
            self.fields['eco_points'].initial = 50
            self.fields['carbon_footprint_saved'].initial = 0.5

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price and price <= 0:
            raise forms.ValidationError("Price must be greater than zero.")
        return price

    def clean_stock(self):
        stock = self.cleaned_data.get('stock')
        if stock and stock < 0:
            raise forms.ValidationError("Stock cannot be negative.")
        return stock

    def clean_description(self):
        description = self.cleaned_data.get('description')
        if description and len(description) < 50:
            raise forms.ValidationError("Description must be at least 50 characters.")
        return description