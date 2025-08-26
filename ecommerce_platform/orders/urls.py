from django.urls import path
from .views import OrderListView, OrderDetailView, CreateOrderView, StripePaymentView

# These are ONLY the URLs for the customer-facing part of the site.
urlpatterns = [
    path('orders/', OrderListView.as_view(), name='order-list'),
    path('orders/<int:pk>/', OrderDetailView.as_view(), name='order-detail'),
    path('orders/create/', CreateOrderView.as_view(), name='order-create'),
    path('payment/', StripePaymentView.as_view(), name='stripe-payment'),
]