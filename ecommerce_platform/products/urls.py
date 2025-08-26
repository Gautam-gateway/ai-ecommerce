from django.urls import path
from .views import ProductListView, ProductDetailView, CategoryListView, ProductRecommendationView,ReviewCreateView 

# These are ONLY the URLs for the customer-facing part of the site.
urlpatterns = [
    path('products/', ProductListView.as_view(), name='product-list'),
    path('products/<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('products/<int:pk>/recommendations/', ProductRecommendationView.as_view(), name='product-recommendations'),
    path('products/<int:pk>/reviews/', ReviewCreateView.as_view(), name='review-create'),
]