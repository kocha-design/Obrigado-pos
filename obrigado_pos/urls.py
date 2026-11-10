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
from sales.views import (
    pos_view, 
    process_checkout, 
    sales_history, 
    dashboard, 
    product_list, 
    add_product, 
    edit_product, 
    delete_product,
    customer_list,    
    add_customer,     
    pay_debt,
    supplier_list, 
    add_supplier, 
    store_settings,
    custom_login,
    custom_logout,
    forgot_password,
    view_receipt,
    landing_page,
    tenant_signup,
    pricing_page,
    privacy_page,
    terms_page,
    superadmin_dashboard,
    superadmin_login,
    superadmin_logout,
    subscription_expired,
    impersonate_tenant,
    login_choice,
    find_store
)

urlpatterns = [
    path('admin/', admin.site.urls),
   path('', landing_page, name='landing_page'), 
    path('dashboard/', dashboard, name='dashboard_home'),
    path('pos/', pos_view, name='pos_home'),   
    path('api/checkout/', process_checkout, name='process_checkout'),
    path('sales-history/', sales_history, name='sales_history'),
    
    # Products
    path('products/', product_list, name='product_list'),
    path('products/add/', add_product, name='add_product'),
    path('products/edit/<int:product_id>/', edit_product, name='edit_product'),
    path('products/delete/<int:product_id>/', delete_product, name='delete_product'),
    
    # Customers
    path('customers/', customer_list, name='customer_list'), 
    path('customers/add/', add_customer, name='add_customer'),
    path('customers/pay-debt/<int:customer_id>/', pay_debt, name='pay_debt'),
    
    # Suppliers (Hizi zilikuwa commented, sasa ziko active)
    path('suppliers/', supplier_list, name='supplier_list'),
    path('suppliers/add/', add_supplier, name='add_supplier'),
    
    # Settings (Hii ilikuwa commented, sasa iko active)
    path('settings/', store_settings, name='store_settings'),
    path('login/', custom_login, name='custom_login'),
    path('logout/', custom_logout, name='custom_logout'),
    path('forgot-password/', forgot_password, name='forgot_password'),
    path('sales-history/receipt/<int:sale_id>/', view_receipt, name='view_receipt'),
    path('signup/', tenant_signup, name='tenant_signup'),
    path('pricing/', pricing_page, name='pricing_page'),
    path('privacy/', privacy_page, name='privacy_page'),
    path('terms/', terms_page, name='terms_page'),
    path('superadmin/login/', superadmin_login, name='superadmin_login'),
    path('superadmin/dashboard/', superadmin_dashboard, name='superadmin_dashboard'),
    path('superadmin/logout/', superadmin_logout, name='superadmin_logout'),
    path('subscription-expired/', subscription_expired, name='subscription_expired'),
    path('superadmin/impersonate/<int:tenant_id>/', impersonate_tenant, name='impersonate_tenant'),
    path('login-choice/', login_choice, name='login_choice'),
    path('find-store/', find_store, name='find_store'),
]

