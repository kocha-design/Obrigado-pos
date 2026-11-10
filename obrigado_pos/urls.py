"""
URL configuration for obrigado_pos project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.contrib import admin
from django.urls import path
from sales.views import (
    pos_view, 
    process_checkout, 
    sales_history, 
    dashboard, 
    product_list, 
    add_product, 
    edit_product, 
    delete_product,
    customer_list,    # <--- Ongeza hii
    add_customer,     # <--- Ongeza hii
    pay_debt
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', dashboard, name='dashboard_home'), 
    path('pos/', pos_view, name='pos_home'),   
    path('api/checkout/', process_checkout, name='process_checkout'),
    path('sales-history/', sales_history, name='sales_history'),
    path('products/', product_list, name='product_list'),
    path('products/add/', add_product, name='add_product'),
    path('products/edit/<int:product_id>/', edit_product, name='edit_product'),
    path('products/delete/<int:product_id>/', delete_product, name='delete_product'),
    path('customers/', customer_list, name='customer_list'), # <--- Hii
    path('customers/add/', add_customer, name='add_customer')
   
]
