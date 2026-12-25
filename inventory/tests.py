from decimal import Decimal

from django.test import TestCase

from .models import Category, Product
from .queries import marketing_products, purchase, raise_gadget_prices, stock_alerts


class ChallengeTests(TestCase):
    def make(self, name, category='Other', **fields):
        defaults = dict(price=100, max_allowed_price=100000, stock_quantity=1000,
                        reorder_level=10, status='NORMAL', warehouse_country='Thailand')
        defaults.update(fields)
        cat, _ = Category.objects.get_or_create(name=category)
        return Product.objects.create(name=name, category=cat, **defaults)

    def names(self, queryset):
        return set(queryset.values_list('name', flat=True))

    def test_challenge_1_nested_q(self):
        self.make('laptop', 'Electronics', price=30000)
        self.make('exactly 10000', 'Electronics', price=10000)
        self.make('discount TH', status='DISCOUNTED')
        self.make('discount CN', status='DISCOUNTED', warehouse_country='China')
        self.make('laptop CN', 'Electronics', price=30000, warehouse_country='China')
        self.assertEqual(self.names(marketing_products()), {'laptop', 'discount TH', 'laptop CN'})

    def test_challenge_2_dynamic_threshold(self):
        self.make('at level', stock_quantity=10)
        self.make('above level', stock_quantity=11)
        self.make('promo below double', stock_quantity=19, is_promotional=True)
        self.make('promo at double', stock_quantity=20, is_promotional=True)
        self.assertEqual(self.names(stock_alerts()), {'at level', 'promo below double'})

    def test_challenge_3_price_ceiling(self):
        normal = self.make('normal', 'Gadgets', price=1000, max_allowed_price=2000)
        capped = self.make('capped', 'Gadgets', price=1000, max_allowed_price=1100)
        other = self.make('other', price=1000)
        with self.assertNumQueries(1):
            self.assertEqual(raise_gadget_prices(), 2)
        for product in (normal, capped, other):
            product.refresh_from_db()
        self.assertEqual(normal.price, Decimal('1150.00'))
        self.assertEqual(capped.price, Decimal('1100.00'))
        self.assertEqual(other.price, Decimal('1000.00'))

    def test_challenge_4_purchase_guard(self):
        product = self.make('phone', price=250, stock_quantity=5)
        with self.assertNumQueries(1):
            self.assertTrue(purchase(product.pk, 3))
        self.assertFalse(purchase(product.pk, 3))  # only 2 left
        product.refresh_from_db()
        self.assertEqual((product.stock_quantity, product.total_sold, product.total_revenue),
                         (2, 3, Decimal('750.00')))
