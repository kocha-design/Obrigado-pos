from django.db import models
from django_tenants.models import TenantMixin, DomainMixin

class Client(TenantMixin):
    name = models.CharField(max_length=100)
    created_on = models.DateField(auto_now_add=True)
    # Unaweza kuongeza fields kama phone, address hapa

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