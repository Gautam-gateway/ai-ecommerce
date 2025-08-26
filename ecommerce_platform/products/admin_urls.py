from django.urls import path
from .views import AdminProductListView, AdminProductDetailView, GenerateDescriptionView, AdminReviewListView, AdminReviewDetailView

urlpatterns = [
    path('products/', AdminProductListView.as_view(), name='admin-product-list-create'),
    path('products/<int:pk>/', AdminProductDetailView.as_view(), name='admin-product-detail'),
    path('products/generate-description/', GenerateDescriptionView.as_view(), name='admin-generate-description'),
    path('reviews/', AdminReviewListView.as_view(), name='admin-review-list'),
    path('reviews/<int:pk>/', AdminReviewDetailView.as_view(), name='admin-review-detail'),
]