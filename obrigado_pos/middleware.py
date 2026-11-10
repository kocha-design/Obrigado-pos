from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone
from customers.models import Client
from django.db import connection

class SubscriptionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Tunataka tu kukagua kama tupo kwenye duka (sio public)
        if connection.schema_name != 'public':
            # Ruhusu kurasa za login, logout, na static zifanye kazi
            allowed_paths = ['/login/', '/logout/', '/forgot-password/', '/static/', '/media/']
            if any(request.path.startswith(path) for path in allowed_paths):
                return self.get_response(request)
            
            # Chukua taarifa za duka hili
            try:
                tenant = Client.objects.get(schema_name=connection.schema_name)
                # Angalia kama trial imeisha
                if tenant.paid_until and tenant.paid_until < timezone.now().date():
                    # Mpeleke kwenye ukurasa wa 'Subscription Expired'
                    return redirect('subscription_expired')
            except Client.DoesNotExist:
                pass
        
        return self.get_response(request)