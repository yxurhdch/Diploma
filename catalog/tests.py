from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Category, Product, ProductInfo, Shop


class CatalogViewsCachedTests(APITestCase):
    def setUp(self):
        self.cat = Category.objects.create(name="Phones")
        self.shop = Shop.objects.create(name="TestShop")
        self.product = Product.objects.create(category=self.cat, name="iPhone", brand="Apple")
        ProductInfo.objects.create(product=self.product, shop=self.shop, sku="SKU1", price=100)

    def test_category_list_cached(self):
        url = reverse('categories')
        r1 = self.client.get(url)
        self.assertEqual(r1.status_code, status.HTTP_200_OK)
        r2 = self.client.get(url)
        self.assertEqual(r2.status_code, status.HTTP_200_OK)

    def test_product_list_cached(self):
        url = reverse('products')
        r = self.client.get(url)
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_product_info_list_cached(self):
        url = reverse('product-infos')
        r = self.client.get(url)
        self.assertEqual(r.status_code, status.HTTP_200_OK)
from django.test import TestCase

# Create your tests here.
