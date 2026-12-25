# Run with: python manage.py shell < challenges_demo.py
# Everything happens in a transaction that is rolled back, so it can be re-run.
from django.db import transaction
from inventory.models import Category, Product
from inventory.queries import marketing_products, purchase, raise_gadget_prices, stock_alerts

with transaction.atomic():
    electronics = Category.objects.create(name='Electronics')
    gadgets = Category.objects.create(name='Gadgets')
    Product.objects.create(name='Laptop', category=electronics, price=32000, max_allowed_price=40000,
                           stock_quantity=50, status='NORMAL', warehouse_country='China')
    Product.objects.create(name='USB Cable', category=electronics, price=150, max_allowed_price=300,
                           stock_quantity=8, status='DISCOUNTED', warehouse_country='Thailand')
    watch = Product.objects.create(name='Smart Watch', category=gadgets, price=4000, max_allowed_price=6000,
                                   stock_quantity=15, is_promotional=True, status='NORMAL', warehouse_country='Japan')
    Product.objects.create(name='Drone', category=gadgets, price=9000, max_allowed_price=10000,
                           stock_quantity=30, status='DISCOUNTED', warehouse_country='China')

    print("=== Challenge 1: marketing search ===")
    print(marketing_products())
    print(marketing_products().query)

    print("\n=== Challenge 2: stock alerts ===")
    print(stock_alerts())
    print(stock_alerts().query)

    print("\n=== Challenge 3: +15% with ceiling ===")
    print("Rows updated:", raise_gadget_prices())
    for p in Product.objects.filter(category=gadgets):
        print(f"{p.name}: {p.price} (max {p.max_allowed_price})")

    print("\n=== Challenge 4: guarded purchase ===")
    print("Buy 10 of 15:", purchase(watch.pk, 10))
    print("Buy 10 more: ", purchase(watch.pk, 10))
    watch.refresh_from_db()
    print(f"stock={watch.stock_quantity} sold={watch.total_sold} revenue={watch.total_revenue}")

    transaction.set_rollback(True)
