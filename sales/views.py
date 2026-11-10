from django.shortcuts import render, redirect
from django.db import connection
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from django.contrib import messages
from django.utils import timezone
from django.db.models import Sum, F
import json
import uuid
from django.contrib.auth import logout
from .models import Sale, SaleItem, Customer
from .forms import ProductForm
from inventory.models import Product, Category
from .forms import CustomerForm
from .forms import SupplierForm
from inventory.models import Supplier
from inventory.models import StoreSettings
from django.contrib.auth import authenticate, login
from customers.models import PasswordResetRequest
from django.db import connection
from .forms import TenantSignupForm
from customers.models import Client, Domain
from django.db import transaction
import uuid
from datetime import timedelta
from django.db import connection 
from customers.models import PageContent
from customers.models import Client

@login_required(login_url='/superadmin/login/')
def superadmin_dashboard(request):
    if not request.user.is_superuser or connection.schema_name != 'public':
        return redirect('landing_page')
    
    tenants = Client.objects.all().order_by('-created_on')
    
    # Mahesabu ya jumla
    total_stores = tenants.count()
    active_stores = tenants.filter(on_trial=False).count()
    trial_stores = tenants.filter(on_trial=True).count()
    
    context = {
        'tenants': tenants,
        'total_stores': total_stores,
        'active_stores': active_stores,
        'trial_stores': trial_stores,
    }
    return render(request, 'superadmin_dashboard.html', context)

def pricing_page(request):
    content = PageContent.objects.filter(page_type='pricing').first()
    return render(request, 'static_page.html', {'content': content, 'page_type': 'pricing'})

def privacy_page(request):
    content = PageContent.objects.filter(page_type='privacy').first()
    return render(request, 'static_page.html', {'content': content, 'page_type': 'privacy'})

def terms_page(request):
    content = PageContent.objects.filter(page_type='terms').first()
    return render(request, 'static_page.html', {'content': content, 'page_type': 'terms'})

def forgot_password(request):
    tenant_name = connection.tenant.name # Inapata jina la duka (mfano: Duka La Familia)
    
    if request.method == 'POST':
        username = request.POST.get('username')
        phone = request.POST.get('phone')
        message = request.POST.get('message')
        
        PasswordResetRequest.objects.create(
            tenant_name=tenant_name,
            username=username,
            phone=phone,
            message=message
        )
        messages.success(request, "Your request has been sent to the administrator. You will be contacted shortly.")
        return redirect('custom_login')
        
    return render(request, 'forgot_password.html', {'tenant_name': tenant_name})

@login_required(login_url='/login/')
def store_settings(request):
    settings, created = StoreSettings.objects.get_or_create(id=1)
    
    if request.method == 'POST':
        settings.store_name = request.POST.get('store_name')
        settings.tin_number = request.POST.get('tin_number')
        settings.address = request.POST.get('address')
        settings.phone = request.POST.get('phone')
        settings.vat_rate = request.POST.get('vat_rate')
        
        # White-Label fields
        settings.custom_brand_name = request.POST.get('custom_brand_name', 'Obrigado POS')
        settings.custom_footer_text = request.POST.get('custom_footer_text', '')
        
        # Logo (kama una image field)
        if 'logo' in request.FILES:
            settings.logo = request.FILES['logo']
        
        settings.save()
        messages.success(request, "Settings updated successfully!")
        return redirect('store_settings')
        
    return render(request, 'settings.html', {'settings': settings})

@login_required(login_url='/login/')
def supplier_list(request):
    suppliers = Supplier.objects.all().order_by('name')
    return render(request, 'supplier_list.html', {'suppliers': suppliers})

@login_required(login_url='/login/')
def add_supplier(request):
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Supplier added successfully!")
            return redirect('supplier_list')
    else:
        form = SupplierForm()
    return render(request, 'add_supplier.html', {'form': form})
@login_required(login_url='/login/')
def customer_list(request):
    customers = Customer.objects.all().order_by('name')
    return render(request, 'customer_list.html', {'customers': customers})

@login_required(login_url='/login/')
def add_customer(request):
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Customer added successfully!")
            return redirect('customer_list')
    else:
        form = CustomerForm()
    return render(request, 'add_customer.html', {'form': form})

@login_required(login_url='/login/')
def pos_view(request):
    if connection.schema_name == 'public':
        return render(request, 'public_home.html') 
    
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.all() # <--- Ongeza hii
    customers = Customer.objects.all()
    
    context = {
        'products': products,
        'categories': categories, # <--- Ongeza hii
        'customers': customers,
    }
    return render(request, 'pos.html', context)

@login_required(login_url='/login/')
@csrf_exempt 
def process_checkout(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            cart_items = data.get('cart', [])
            amount_paid = float(data.get('amount_paid', 0))
            payment_type = data.get('payment_type', 'cash') # 'cash' au 'credit'
            customer_id = data.get('customer_id') # Optional
            
            if not cart_items:
                return JsonResponse({'success': False, 'error': 'Cart is empty'})

            with transaction.atomic():
                subtotal = 0
                for item in cart_items:
                    product = Product.objects.get(id=item['id'])
                    if product.stock_qty < item['qty']:
                        return JsonResponse({'success': False, 'error': f'Not enough stock for {product.name}'})
                    subtotal += float(product.selling_price) * item['qty']

                vat_amount = subtotal * 0.18
                total = subtotal + vat_amount
                
                customer = None
                if payment_type == 'credit':
                    if not customer_id:
                        return JsonResponse({'success': False, 'error': 'Please select a customer for credit sale'})
                    customer = Customer.objects.get(id=customer_id)
                    # Angalia kama deni linazidi credit limit
                    if (float(customer.outstanding_balance) + total) > float(customer.credit_limit):
                        return JsonResponse({'success': False, 'error': 'Credit limit exceeded!'})
                    amount_paid = 0 # Hakuna pesa iliyolipwa kwa sasa
                else:
                    if amount_paid < total:
                        return JsonResponse({'success': False, 'error': 'Amount paid is less than total'})

                change = amount_paid - total
                if change < 0: change = 0

                receipt_no = f"RCPT-{uuid.uuid4().hex[:8].upper()}"
                sale = Sale.objects.create(
                    receipt_no=receipt_no,
                    cashier=request.user,
                    customer=customer, # Hifadhi mteja kama alichaguliwa
                    subtotal=subtotal,
                    vat_amount=vat_amount,
                    total=total,
                    amount_paid=amount_paid,
                    change=change,
                    status='completed'
                )

                for item in cart_items:
                    product = Product.objects.get(id=item['id'])
                    SaleItem.objects.create(
                        sale=sale,
                        product=product,
                        qty=item['qty'],
                        unit_price=product.selling_price,
                        line_total=float(product.selling_price) * item['qty']
                    )
                    product.stock_qty -= item['qty']
                    product.save()

                # Kama ni Mkopo, ongeza deni kwa mteja
                if payment_type == 'credit' and customer:
                    customer.outstanding_balance = float(customer.outstanding_balance) + total
                    customer.save()

            return JsonResponse({
                'success': True, 
                'receipt_no': receipt_no,
                'change': change,
                'total': total
            })

        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required(login_url='/login/')
@csrf_exempt # Kwa majaribio. Kwenye production tutaweka ulinzi wa CSRF
def process_checkout(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            cart_items = data.get('cart', [])
            amount_paid = float(data.get('amount_paid', 0))
            
            if not cart_items:
                return JsonResponse({'success': False, 'error': 'Cart is empty'})

            with transaction.atomic():
                subtotal = 0
                # 1. Hesabu Subtotal na hakikisha stock ipo
                for item in cart_items:
                    product = Product.objects.get(id=item['id'])
                    if product.stock_qty < item['qty']:
                        return JsonResponse({'success': False, 'error': f'Not enough stock for {product.name}'})
                    
                    subtotal += float(product.selling_price) * item['qty']

                vat_amount = subtotal * 0.18 # VAT 18%
                total = subtotal + vat_amount
                
                if amount_paid < total:
                    return JsonResponse({'success': False, 'error': 'Amount paid is less than total'})

                change = amount_paid - total
                
                # 2. Unda Sale
                receipt_no = f"RCPT-{uuid.uuid4().hex[:8].upper()}"
                sale = Sale.objects.create(
                    receipt_no=receipt_no,
                    cashier=request.user,
                    subtotal=subtotal,
                    vat_amount=vat_amount,
                    total=total,
                    amount_paid=amount_paid,
                    change=change,
                    status='completed'
                )

                # 3. Unda SaleItems na Punguza Stock
                for item in cart_items:
                    product = Product.objects.get(id=item['id'])
                    
                    SaleItem.objects.create(
                        sale=sale,
                        product=product,
                        qty=item['qty'],
                        unit_price=product.selling_price,
                        line_total=float(product.selling_price) * item['qty']
                    )
                    
                    # Punguza stock
                    product.stock_qty -= item['qty']
                    product.save()

            # Rudisha majibu kwa JavaScript
            return JsonResponse({
                'success': True, 
                'receipt_no': receipt_no,
                'change': change,
                'total': total
            })

        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required(login_url='/login/')
def sales_history(request):
    # Vuta mauzo yote, yaliyopangwa kuanzia ya karibuni
    sales = Sale.objects.all().order_by('-created_at')
    
    context = {
        'sales': sales,
    }
    return render(request, 'sales_history.html', context)


# Dashboard View
@login_required(login_url='/login/')
def dashboard(request):
    # Angalia kama tupo kwenye public schema
    if connection.schema_name == 'public':
        # Kama tupo public, mpeleke kwenye landing page
        return redirect('landing_page')
    
    # Kama tupo kwenye duka, endelea na dashboard
    today = timezone.now().date()
    today_sales = Sale.objects.filter(created_at__date=today, status='completed')
    
    total_sales_today = today_sales.aggregate(Sum('total'))['total__sum'] or 0
    transactions_today = today_sales.count()
    
    low_stock_products = Product.objects.filter(is_active=True, stock_qty__lte=F('low_stock_alert'))
    
    context = {
        'total_sales_today': total_sales_today,
        'transactions_today': transactions_today,
        'low_stock_count': low_stock_products.count(),
        'low_stock_products': low_stock_products[:5],
        'recent_sales': Sale.objects.all().order_by('-created_at')[:5],
    }
    return render(request, 'dashboard.html', context)

# POS View
@login_required(login_url='/login/')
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

@login_required(login_url='/login/')
def product_list(request):
    products = Product.objects.all().order_by('name')
    categories = Category.objects.all()
    
    context = {
        'products': products,
        'categories': categories,
    }
    return render(request, 'products.html', context)

@login_required(login_url='/login/')
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Product added successfully!")
            return redirect('product_list')
    else:
        form = ProductForm()
    
    # Kama tunataka kutumia Modal, tunarudisha form tu
    categories = Category.objects.all()
    return render(request, 'add_product.html', {'form': form, 'categories': categories})

@login_required(login_url='/login/')
def edit_product(request, product_id):
    product = Product.objects.get(id=product_id)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product updated successfully!")
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'edit_product.html', {'form': form, 'product': product})

@login_required(login_url='/login/')
def delete_product(request, product_id):
    product = Product.objects.get(id=product_id)
    if request.method == 'POST':
        product.delete()
        messages.success(request, "Product deleted successfully!")
        return redirect('product_list')
    
    return render(request, 'delete_product.html', {'product': product})

@login_required(login_url='/login/')
def pay_debt(request, customer_id):
    customer = Customer.objects.get(id=customer_id)
    
    if request.method == 'POST':
        amount = float(request.POST.get('amount', 0))
        if amount > 0 and amount <= float(customer.outstanding_balance):
            customer.outstanding_balance -= amount
            customer.save()
            messages.success(request, f"Debt of TZS {amount} paid successfully!")
            return redirect('customer_list')
        else:
            messages.error(request, "Invalid amount!")
    
    return render(request, 'pay_debt.html', {'customer': customer})

def custom_logout(request):
    logout(request)
    if connection.schema_name == 'public':
        return redirect('landing_page')
    return redirect('custom_login')

def custom_login(request):
    # Angalia kama tupo kwenye public schema
    if connection.schema_name == 'public':
        return redirect('landing_page')
    
    if request.user.is_authenticated:
        return redirect('dashboard_home')
        
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('dashboard_home')
        else:
            messages.error(request, "Invalid username or password.")
            
    return render(request, 'login.html')

@login_required(login_url='/login/')
def view_receipt(request, sale_id):
    # Vuta mauzo husika pamoja na vitu vyake (SaleItems)
    sale = Sale.objects.get(id=sale_id)
    items = sale.items.all() # Inatumia related_name='items' tuliyoweka kwenye SaleItem model
    
    # Chukua settings za duka kwa ajili ya kichwa cha risiti
    store = StoreSettings.objects.first()
    
    context = {
        'sale': sale,
        'items': items,
        'store': store,
    }
    return render(request, 'receipt.html', context)

def landing_page(request):
    # Kama mtu tayari ameingia, mpeleke kwenye dashboard yake
    if request.user.is_authenticated:
        if request.user.is_superuser and connection.schema_name == 'public':
            return redirect('superadmin_dashboard')
        elif connection.schema_name != 'public':
            return redirect('dashboard_home')
    
    if connection.schema_name != 'public':
        return redirect('custom_login')
    
    return render(request, 'landing_page.html')

def tenant_signup(request):
    if connection.schema_name != 'public':
        return redirect('custom_login')
        
    if request.method == 'POST':
        form = TenantSignupForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    # 1. Unda Tenant (Duka Jipya)
                    subdomain = form.cleaned_data['subdomain']
                    store_name = form.cleaned_data['store_name']
                    
                    # Hesabu tarehe ya mwisho wa trial (Siku 5 kuanzia leo)
                    from django.utils import timezone
                    from datetime import timedelta
                    trial_end_date = timezone.now().date() + timedelta(days=5)
                    
                    tenant = Client(
                        schema_name=subdomain,
                        name=store_name,
                        paid_until=trial_end_date,
                        on_trial=True
                    )
                    tenant.save()
                    
                    # 2. Unganisha Domain (Subdomain)
                    domain = Domain(
                        domain=f"{subdomain}.localhost",
                        tenant=tenant,
                        is_primary=True
                    )
                    domain.save()
                    
                    # 3. Unda Admin (Superuser) wa Duka
                    # Tunatengeneza user kwenye schema ya duka
                    old_tenant = connection.tenant
                    connection.set_tenant(tenant)
                    
                    from django.contrib.auth.models import User
                    user = User.objects.create_superuser(
                        username=form.cleaned_data['owner_name'].lower().replace(" ", ""),
                        email=form.cleaned_data['email'],
                        password=form.cleaned_data['password']
                    )
                    
                    # Rudisha connection kwenye public schema
                    connection.set_tenant(old_tenant)
                    
                messages.success(request, "Your store has been created! Please login to continue.")
                return redirect(f'http://{subdomain}.localhost:8000/login/')
                
            except Exception as e:
                messages.error(request, f"Error creating store: {str(e)}")
    else:
        form = TenantSignupForm()
        
    return render(request, 'signup.html', {'form': form})


def superadmin_login(request):
    # Angalia kama tupo kwenye public schema
    if connection.schema_name != 'public':
        return redirect('landing_page')
    
    if request.user.is_authenticated and request.user.is_superuser:
        return redirect('superadmin_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None and user.is_superuser:
            login(request, user)
            return redirect('superadmin_dashboard')
        else:
            messages.error(request, "Invalid credentials or you are not a Super Admin.")
            
    return render(request, 'superadmin_login.html')

def superadmin_logout(request):
    logout(request)
    return redirect('superadmin_login')

def subscription_expired(request):
    return render(request, 'subscription_expired.html')


from django.contrib.auth import login
from django.contrib.auth.models import User

@login_required(login_url='/superadmin/login/')
def impersonate_tenant(request, tenant_id):
    if not request.user.is_superuser or connection.schema_name != 'public':
        return redirect('landing_page')
    
    tenant = Client.objects.get(id=tenant_id)
    
    # Hifadhi super admin katika session ili uweze kurudi
    request.session['superadmin_id'] = request.user.id
    
    # Ingia kwenye schema ya duka
    old_tenant = connection.tenant
    connection.set_tenant(tenant)
    
    # Tafuta admin wa duka hilo (au unda mmoja)
    try:
        store_admin = User.objects.filter(is_superuser=True).first()
        if store_admin:
            login(request, store_admin, backend='django.contrib.auth.backends.ModelBackend')
    except User.DoesNotExist:
        messages.error(request, "No admin found for this store.")
        connection.set_tenant(old_tenant)
        return redirect('superadmin_dashboard')
    
    # Rudisha connection kwenye public schema
    connection.set_tenant(old_tenant)
    
    return redirect('dashboard_home')

def login_choice(request):
    # Kama mtu tayari ameingia, mpeleke kwenye dashboard yake
    if request.user.is_authenticated:
        if request.user.is_superuser and connection.schema_name == 'public':
            return redirect('superadmin_dashboard')
        elif connection.schema_name != 'public':
            return redirect('dashboard_home')
    
    return render(request, 'login_choice.html')

from customers.models import Client

def find_store(request):
    if request.method == 'POST':
        query = request.POST.get('query', '').lower().strip()
        
        # Tafuta duka kwa jina au subdomain
        tenant = Client.objects.filter(
            schema_name__icontains=query
        ).exclude(schema_name='public').first()
        
        if not tenant:
            tenant = Client.objects.filter(
                name__icontains=query
            ).exclude(schema_name='public').first()
        
        if tenant:
            return redirect(f'http://{tenant.schema_name}.localhost:8000/login/')
        else:
            messages.error(request, "Store not found. Please check your store name or contact support.")
    
    return render(request, 'find_store.html')