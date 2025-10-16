from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, permissions
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page

from .models import Category, Product, ProductInfo
from .serializers import CategorySerializer, ProductInfoSerializer, ProductSerializer


@method_decorator(cache_page(60), name='dispatch')
class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


@method_decorator(cache_page(60), name='dispatch')
class ProductListView(generics.ListAPIView):
    queryset = Product.objects.select_related('category').all()
    serializer_class = ProductSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["category"]
    search_fields = ["name", "brand", "model", "description"]
    permission_classes = [permissions.AllowAny]


class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.objects.select_related('category').prefetch_related('parameters').all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]


@method_decorator(cache_page(60), name='dispatch')
class ProductInfoListView(generics.ListAPIView):
    queryset = ProductInfo.objects.select_related('product', 'shop').all()
    serializer_class = ProductInfoSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["shop", "product", "product__category"]
    search_fields = ["sku"]
    permission_classes = [permissions.AllowAny]

# Create your views here.
