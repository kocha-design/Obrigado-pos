from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from django.db import connection
from django_tenants.utils import tenant_context
from customers.models import Client, Domain
import random

class Command(BaseCommand):
    help = 'Seeds 5 sample stores with data for testing'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING("Starting seed process..."))

        # Data za majaribio kwa ajili ya maduka
        store_samples = [
            {
                'subdomain': 'dukalafamilia',
                'name': 'Duka La Familia',
                'owner': 'brian',
                'email': 'brian@example.com',
                'brand': 'Duka La Familia',
                'phone': '0712345678',
                'tin': '123-456-789',
            },
            {
                'subdomain': 'supermarketplus',
                'name': 'Supermarket Plus',
                'owner': 'amina',
                'email': 'amina@example.com',
                'brand': 'Supermarket Plus',
                'phone': '0754321987',
                'tin': '987-654-321',
            },
            {
                'subdomain': 'majipharmacy',
                'name': 'Maji Pharmacy',
                'owner': 'joseph',
                'email': 'joseph@example.com',
                'brand': 'Maji Pharmacy',
                'phone': '0765112233',
                'tin': '555-666-777',
            },
            {
                'subdomain': 'mshalehardware',
                'name': 'Mshale Hardware',
                'owner': 'grace',
                'email': 'grace@example.com',
                'brand': 'Mshale Hardware',
                'phone': '0788990011',
                'tin': '111-222-333',
            },
            {
                'subdomain': 'quickmart',
                'name': 'Quick Mart',
                'owner': 'david',
                'email': 'david@example.com',
                'brand': 'Quick Mart',
                'phone': '0700112233',
                'tin': '444-555-666',
            },
        ]

        for store in store_samples:
            self.stdout.write(f"\n--- Processing store: {store['name']} ---")

            # 1. Unda Tenant (kama haipo)
            tenant, created = Client.objects.get_or_create(
                schema_name=store['subdomain'],
                defaults={
                    'name': store['name'],
                    'paid_until': timezone.now().date() + timedelta(days=5),
                    'on_trial': True
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"  ✓ Tenant created: {store['name']}"))
            else:
                self.stdout.write(f"  ⚠ Tenant already exists, skipping creation.")

            # 2. Unda Domain
            domain, d_created = Domain.objects.get_or_create(
                domain=f"{store['subdomain']}.localhost",
                defaults={'tenant': tenant, 'is_primary': True}
            )
            if d_created:
                self.stdout.write(self.style.SUCCESS(f"  ✓ Domain created: {store['subdomain']}.localhost"))

            # 3. Ingia kwenye schema ya duka na kuweka data
            try:
                with tenant_context(tenant):
                    from django.contrib.auth.models import User
                    from inventory.models import Category, Product, StoreSettings, Supplier
                    from sales.models import Customer

                    # 3a. Unda Admin (Superuser) wa duka
                    if not User.objects.filter(username=store['owner']).exists():
                        User.objects.create_superuser(
                            username=store['owner'],
                            email=store['email'],
                            password='password123'  # Default password
                        )
                        self.stdout.write(self.style.SUCCESS(f"  ✓ Admin user created: {store['owner']} (password: password123)"))

                    # 3b. Unda StoreSettings
                    settings, _ = StoreSettings.objects.get_or_create(id=1)
                    settings.store_name = store['name']
                    settings.custom_brand_name = store['brand']
                    settings.phone = store['phone']
                    settings.tin_number = store['tin']
                    settings.address = f"Dar es Salaam, Tanzania"
                    settings.vat_rate = 18.00
                    settings.save()
                    self.stdout.write(self.style.SUCCESS(f"  ✓ Settings saved"))

                    # 3c. Unda Categories na Products
                    categories_data = [
                        {'name': 'Drinks', 'products': [('Coca Cola 500ml', 1000, 1500, 50), ('Fanta 500ml', 1000, 1500, 40), ('Water 1L', 500, 1000, 100)]},
                        {'name': 'Snacks', 'products': [('Bread', 800, 1200, 20), ('Biscuits', 500, 800, 60), ('Chips', 1000, 1500, 30)]},
                        {'name': 'Groceries', 'products': [('Sugar 1kg', 2000, 2500, 30), ('Rice 1kg', 1500, 2000, 25), ('Cooking Oil 1L', 3000, 4000, 15)]},
                    ]

                    for cat_data in categories_data:
                        category, _ = Category.objects.get_or_create(name=cat_data['name'])
                        
                        for p_name, p_cost, p_price, p_stock in cat_data['products']:
                            Product.objects.get_or_create(
                                name=p_name,
                                defaults={
                                    'category': category,
                                    'cost_price': p_cost,
                                    'selling_price': p_price,
                                    'stock_qty': p_stock,
                                    'low_stock_alert': 5,
                                    'barcode': f"{random.randint(100000, 999999)}"
                                }
                            )
                    self.stdout.write(self.style.SUCCESS(f"  ✓ Categories and Products created"))

                    # 3d. Unda Customers
                    customers_data = [
                        ('Mary John', '0712345678', 'mary@example.com'),
                        ('Peter Msude', '0788765432', 'peter@example.com'),
                        ('Asha Mwita', '0711223344', None),
                    ]
                    for c_name, c_phone, c_email in customers_data:
                        Customer.objects.get_or_create(
                            name=c_name,
                            defaults={
                                'phone': c_phone,
                                'email': c_email,
                                'credit_limit': 100000.00,
                                'outstanding_balance': 0.00
                            }
                        )
                    self.stdout.write(self.style.SUCCESS(f"  ✓ Customers created"))

                    # 3e. Unda Suppliers
                    suppliers_data = [
                        ('Tanzania Co.', '0711111111', 'info@tzco.tz', 'Dar es Salaam'),
                        ('ABC Supplies', '0722222222', 'abc@sup.co.tz', 'Arusha'),
                    ]
                    for s_name, s_phone, s_email, s_addr in suppliers_data:
                        Supplier.objects.get_or_create(
                            name=s_name,
                            defaults={
                                'phone': s_phone,
                                'email': s_email,
                                'address': s_addr
                            }
                        )
                    self.stdout.write(self.style.SUCCESS(f"  ✓ Suppliers created"))

            except Exception as e:
                self.stdout.write(self.style.ERROR(f"  ✗ Error processing {store['name']}: {str(e)}"))

        self.stdout.write(self.style.SUCCESS("\n========================================="))
        self.stdout.write(self.style.SUCCESS("✓ SEED PROCESS COMPLETED SUCCESSFULLY!"))
        self.stdout.write(self.style.SUCCESS("========================================="))
        self.stdout.write("\nLogin Credentials for All Stores:")
        self.stdout.write("  Username: [owner name], Password: password123")
        self.stdout.write("  Example: http://dukalafamilia.localhost:8000/login/")