from rest_framework import serializers

from .models import Order, OrderItem
from catalog.serializers import ProductInfoSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    product_info = ProductInfoSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "product_info", "quantity", "price", "total_price"]
        read_only_fields = ["total_price"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    total_amount = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = Order
        fields = ["id", "status", "address", "created_at", "updated_at", "items", "total_amount"]


