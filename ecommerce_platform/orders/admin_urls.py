from django.urls import path
from .views import AdminOrderListView, AdminOrderDetailView

urlpatterns = [
    path('orders/', AdminOrderListView.as_view(), name='admin-order-list'),
    path('orders/<int:pk>/', AdminOrderDetailView.as_view(), name='admin-order-update'),
]