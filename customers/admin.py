from django.contrib import admin
from .models import Client, Domain, PasswordResetRequest, PageContent

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('name', 'schema_name', 'created_on', 'on_trial', 'paid_until')
    search_fields = ('name', 'schema_name')
    ordering = ('-created_on',)

@admin.register(Domain)
class DomainAdmin(admin.ModelAdmin):
    list_display = ('domain', 'tenant', 'is_primary')
    search_fields = ('domain',)

@admin.register(PasswordResetRequest)
class PasswordResetRequestAdmin(admin.ModelAdmin):
    list_display = ('tenant_name', 'username', 'phone', 'is_resolved', 'created_at')
    list_filter = ('is_resolved',)
    actions = ['mark_as_resolved']

    def mark_as_resolved(self, request, queryset):
        queryset.update(is_resolved=True)
        self.message_user(request, "Selected requests marked as resolved.")
    mark_as_resolved.short_description = "Mark as resolved"
    
@admin.register(PageContent)
class PageContentAdmin(admin.ModelAdmin):
    list_display = ('page_type', 'title', 'updated_at')