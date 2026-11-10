from django.contrib import admin
from .models import Client, Domain, PasswordResetRequest

admin.site.register(Client)
admin.site.register(Domain)
admin.site.register(PasswordResetRequest)