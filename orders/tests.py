from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from catalog.models import Category, Product, ProductInfo, Shop
from .models import Order


User = get_user_model()


class BasketViewTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='u', password='p')
        self.client.force_authenticate(self.user)
        self.cat = Category.objects.create(name="Phones")
        self.shop = Shop.objects.create(name="TestShop")
        self.product = Product.objects.create(category=self.cat, name="iPhone", brand="Apple")
        self.pi = ProductInfo.objects.create(product=self.product, shop=self.shop, sku="SKU1", price=100)

    def test_get_basket(self):
        url = reverse('basket')
        r = self.client.get(url)
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_add_item(self):
        url = reverse('basket')
        r = self.client.post(url, {"product_info": self.pi.id, "quantity": 2}, format='json')
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)


class OrderConfirmTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='u2', password='p')
        self.client.force_authenticate(self.user)
        self.cat = Category.objects.create(name="Phones")
        self.shop = Shop.objects.create(name="TestShop")
        self.product = Product.objects.create(category=self.cat, name="iPhone", brand="Apple")
        self.pi = ProductInfo.objects.create(product=self.product, shop=self.shop, sku="SKU1", price=100)
        # put item to basket
        basket = Order.objects.get_or_create(user=self.user, status=Order.STATUS_BASKET)[0]
        basket.items.create(product_info=self.pi, quantity=1, price=100)

    def test_confirm(self):
        url = reverse('order-confirm')
        r = self.client.post(url, {"address_id": 1}, format='json')
        self.assertEqual(r.status_code, status.HTTP_200_OK)


class OrderStatusAdminViewTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(username='admin', password='p', email='a@a.a')
        self.client.force_authenticate(self.admin)
        self.user = User.objects.create_user(username='buyer', password='p')
        self.order = Order.objects.create(user=self.user, status=Order.STATUS_NEW)

    def test_update_status(self):
        url = reverse('order-status-admin', args=[self.order.id])
        r = self.client.post(url, {"status": Order.STATUS_SENT}, format='json')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
from django.test import TestCase

# Create your tests here.
