"""Part 6 solutions: every calculation runs in the database, not in Python."""
from decimal import Decimal

from django.db.models import Case, F, Q, When
from django.db.models.functions import Round
from django.db.models.lookups import GreaterThan

from .models import Product


def marketing_products():
    """Challenge 1: (Electronics AND price > 10,000) OR (DISCOUNTED AND NOT China)."""
    return Product.objects.filter(
        Q(category__name='Electronics', price__gt=10000)
        | (Q(status='DISCOUNTED') & ~Q(warehouse_country='China'))
    )


def stock_alerts():
    """Challenge 2: compare each row's stock with that same row's threshold."""
    return Product.objects.filter(
        Q(stock_quantity__lte=F('reorder_level'))
        | Q(is_promotional=True, stock_quantity__lt=F('reorder_level') * 2)
    )


def raise_gadget_prices():
    """Challenge 3: +15% on Gadgets, capped at max_allowed_price, in one UPDATE."""
    new_price = Round(F('price') * Decimal('1.15'), 2)
    return Product.objects.filter(category__name='Gadgets').update(
        price=Case(
            When(GreaterThan(new_price, F('max_allowed_price')), then=F('max_allowed_price')),
            default=new_price,
        )
    )


def purchase(product_id, quantity):
    """Challenge 4: the stock guard is in the UPDATE's WHERE clause.

    Returns True if the sale happened, False if there was not enough stock.
    """
    if quantity <= 0:
        raise ValueError("quantity must be positive")
    updated = Product.objects.filter(
        pk=product_id, stock_quantity__gte=quantity
    ).update(
        stock_quantity=F('stock_quantity') - quantity,
        total_sold=F('total_sold') + quantity,
        total_revenue=F('total_revenue') + F('price') * quantity,
    )
    return updated == 1
