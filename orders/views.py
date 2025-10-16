from django.db import transaction
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.core.mail import send_mail

from celery import shared_task

from catalog.models import ProductInfo
from .models import Order, OrderItem
from .serializers import OrderSerializer


def _get_or_create_basket(user):
    basket, _ = Order.objects.get_or_create(user=user, status=Order.STATUS_BASKET)
    return basket


class BasketView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        basket = _get_or_create_basket(request.user)
        return Response(OrderSerializer(basket).data)

    @transaction.atomic
    def post(self, request):
        product_info_id = request.data.get("product_info")
        quantity = int(request.data.get("quantity", 1))
        if not product_info_id:
            return Response({"detail": "product_info is required"}, status=400)
        product_info = ProductInfo.objects.select_for_update().filter(pk=product_info_id).first()
        if not product_info:
            return Response({"detail": "product_info not found"}, status=404)
        if quantity <= 0:
            return Response({"detail": "quantity must be > 0"}, status=400)
        basket = _get_or_create_basket(request.user)
        item, created = OrderItem.objects.select_for_update().get_or_create(
            order=basket,
            product_info=product_info,
            defaults={"quantity": quantity, "price": product_info.price},
        )
        if not created:
            item.quantity += quantity
            item.price = product_info.price
            item.save()
        return Response(OrderSerializer(basket).data, status=status.HTTP_201_CREATED)

    @transaction.atomic
    def delete(self, request):
        product_info_id = request.data.get("product_info")
        basket = _get_or_create_basket(request.user)
        if product_info_id:
            OrderItem.objects.filter(order=basket, product_info_id=product_info_id).delete()
        else:
            basket.items.all().delete()
        return Response(OrderSerializer(basket).data)


class OrdersListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).exclude(status=Order.STATUS_BASKET).order_by('-created_at')


class OrderConfirmView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        address_id = request.data.get("address_id")
        if not address_id:
            return Response({"detail": "address_id is required"}, status=400)
        basket = _get_or_create_basket(request.user)
        if not basket.items.exists():
            return Response({"detail": "basket is empty"}, status=400)
        basket.address_id = address_id
        basket.status = Order.STATUS_NEW
        basket.save()
        # email notifications asynchronously
        send_order_emails.delay(
            basket_id=basket.pk,
            user_email=request.user.email or '',
            username=request.user.username,
            total=str(basket.total_amount),
        )
        # Create a new empty basket
        Order.objects.get_or_create(user=request.user, status=Order.STATUS_BASKET)
        return Response(OrderSerializer(basket).data)


@shared_task
def send_order_emails(basket_id: int, user_email: str, username: str, total: str) -> None:
    recipients = [user_email] if user_email else []
    try:
        send_mail(
            subject='Order received',
            message=f'Order #{basket_id} has been created. Total: {total}',
            from_email=None,
            recipient_list=recipients,
            fail_silently=True,
        )
        send_mail(
            subject='New order for processing',
            message=f'Order #{basket_id} from user {username}',
            from_email=None,
            recipient_list=['admin@example.com'],
            fail_silently=True,
        )
    except Exception:
        # Celery will log exceptions; we avoid raising to not retry endlessly without setup
        raise


class OrderStatusAdminView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request, order_id: int):
        status_value = request.data.get('status')
        if status_value not in dict(Order.STATUS_CHOICES):
            return Response({"detail": "invalid status"}, status=400)
        try:
            order = Order.objects.get(pk=order_id)
        except Order.DoesNotExist:
            return Response({"detail": "order not found"}, status=404)
        order.status = status_value
        order.save(update_fields=['status', 'updated_at'])
        return Response(OrderSerializer(order).data)

# Create your views here.
