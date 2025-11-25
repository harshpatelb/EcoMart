# accounts/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import EcoUser, SellerRequest  # Make sure SellerRequest is imported


class EcoUserCreationForm(UserCreationForm):
    class Meta:
        model = EcoUser
        fields = ('username', 'email', 'phone', 'avatar')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove role field from form - everyone registers as customer by default
        if 'role' in self.fields:
            del self.fields['role']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'customer'  # Always set to customer by default
        if commit:
            user.save()
        return user


class SellerRequestForm(forms.ModelForm):
    class Meta:
        model = SellerRequest
        fields = ['company_name', 'business_description', 'tax_id', 'business_license', 'website', 'phone', 'address']
        widgets = {
            'business_description': forms.Textarea(attrs={'rows': 4}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tax_id'].required = False