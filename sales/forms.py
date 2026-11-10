from django import forms
from inventory.models import Product

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'barcode', 'category', 'cost_price', 'selling_price', 'stock_qty', 'low_stock_alert']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Product Name'}),
            'barcode': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Barcode (Optional)'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'cost_price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Cost Price'}),
            'selling_price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Selling Price'}),
            'stock_qty': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Initial Stock'}),
            'low_stock_alert': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Low Stock Alert (e.g., 5)'}),
        }