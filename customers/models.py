from django.db import models
from django_tenants.models import TenantMixin, DomainMixin
from django.utils import timezone
from datetime import timedelta

class Client(TenantMixin):
    name = models.CharField(max_length=100)
    created_on = models.DateField(auto_now_add=True)
    paid_until = models.DateField(null=True, blank=True)
    on_trial = models.BooleanField(default=True)
    
def save(self, *args, **kwargs):
    if not self.paid_until:
        # Weka siku 5 kuanzia leo (Trial)
        self.paid_until = timezone.now().date() + timedelta(days=5)
    super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Domain(DomainMixin):
    pass

class PasswordResetRequest(models.Model):
    tenant_name = models.CharField(max_length=150)
    username = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    message = models.TextField(blank=True, null=True)
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.tenant_name} - {self.username}"
    
class PageContent(models.Model):
    PAGE_CHOICES = (
        ('pricing', 'Pricing'),
        ('privacy', 'Privacy Policy'),
        ('terms', 'Terms & Conditions'),
    )
    page_type = models.CharField(max_length=20, choices=PAGE_CHOICES, unique=True)
    title = models.CharField(max_length=200)
    content = models.TextField(help_text="You can use HTML here.")
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.get_page_type_display()