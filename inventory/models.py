from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Supplier(models.Model):
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=150)
    barcode = models.CharField(max_length=50, unique=True, blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='products')
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    cost_price = models.DecimalField(max_digits=10, decimal_places=2)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_qty = models.IntegerField(default=0)
    low_stock_alert = models.IntegerField(default=5) # Ikimfikia hii, mfumo unatoa tahadhari
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.stock_qty})"
    
class StoreSettings(models.Model):
    store_name = models.CharField(max_length=150, default="My Store")
    tin_number = models.CharField(max_length=50, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    vat_rate = models.DecimalField(max_digits=5, decimal_places=2, default=18.00)

    def __str__(self):
        return self.store_name
    
class StoreSettings(models.Model):
    # ... fields zilizopo ...
    store_name = models.CharField(max_length=150, default="My Store")
    tin_number = models.CharField(max_length=50, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    vat_rate = models.DecimalField(max_digits=5, decimal_places=2, default=18.00)
    
    # === MPYA: Kwa ajili ya White-Label ===
    custom_brand_name = models.CharField(max_length=100, default="Obrigado POS", help_text="The name shown in the footer and topbar.")
    custom_footer_text = models.CharField(max_length=200, blank=True, null=True, help_text="Optional. Leave blank for default.")
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)