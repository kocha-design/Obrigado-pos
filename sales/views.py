from django.shortcuts import render
from django.db import connection
from django.contrib.auth.decorators import login_required # <--- Ongeza hii
from inventory.models import Product, Category

@login_required(login_url='/admin/login/') # <--- Ongeza hii
def pos_view(request):
    if connection.schema_name == 'public':
        return render(request, 'public_home.html') 
    
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.all()
    
    context = {
        'products': products,
        'categories': categories,
    }
    return render(request, 'pos.html', context)