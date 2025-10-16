"""
URL configuration for shop project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

urlpatterns = [
    # Optional Jet admin if installed
    path('jet/', include('jet.urls', 'jet')),
    path('jet/dashboard/', include('jet.dashboard.urls', 'jet-dashboard')),
    path('admin/', admin.site.urls),
    # Auth & Users
    path('api/auth/register/', __import__('users.views').views.RegistrationView.as_view(), name='register'),
    path('api/auth/token/', __import__('users.views').views.ObtainAuthTokenView.as_view(), name='token'),
    path('api/addresses/', __import__('users.views').views.DeliveryAddressListCreateView.as_view(), name='addresses'),
    path('api/addresses/<int:pk>/', __import__('users.views').views.DeliveryAddressDetailView.as_view(), name='address-detail'),
    # Catalog
    path('api/categories/', __import__('catalog.views').views.CategoryListView.as_view(), name='categories'),
    path('api/products/', __import__('catalog.views').views.ProductListView.as_view(), name='products'),
    path('api/products/<int:pk>/', __import__('catalog.views').views.ProductDetailView.as_view(), name='product-detail'),
    path('api/product-infos/', __import__('catalog.views').views.ProductInfoListView.as_view(), name='product-infos'),
    # Basket & Orders
    path('api/basket/', __import__('orders.views').views.BasketView.as_view(), name='basket'),
    path('api/orders/', __import__('orders.views').views.OrdersListView.as_view(), name='orders'),
    path('api/orders/confirm/', __import__('orders.views').views.OrderConfirmView.as_view(), name='order-confirm'),
    path('api/admin/orders/<int:order_id>/status/', __import__('orders.views').views.OrderStatusAdminView.as_view(), name='order-status-admin'),
    # Import
    path('api/import/yaml/', __import__('importers.views').views.ImportYAMLView.as_view(), name='import-yaml'),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    # Throttle test
    path('api/ping/', __import__('users.views').views.ThrottledPingView.as_view(), name='ping'),
    # Error demo for Sentry/Rollbar
    path('api/error-demo/', __import__('users.views').views.ForceErrorView.as_view(), name='error-demo'),
]
