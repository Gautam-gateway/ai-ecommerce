from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, IsAuthenticated # Added IsAuthenticated

# Imports from your existing file
from .models import Product, Category, Review # Added Review
from .serializers import ProductSerializer, CategorySerializer, ReviewSerializer # Added ReviewSerializer
from .permissions import IsAdminOrReadOnly
from ecommerce_platform.ai_services import generate_product_description
from .recommendations import get_product_recommendations

# --- Customer-Facing Views ---

class ProductListView(generics.ListAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class ProductRecommendationView(generics.ListAPIView):
    serializer_class = ProductSerializer
    def get_queryset(self):
        product_id = self.kwargs['pk']
        return get_product_recommendations(product_id)

# --- THIS IS THE NEW VIEW WE ARE ADDING ---
class ReviewCreateView(generics.CreateAPIView):
    """
    An API view that allows an authenticated user to post a review for a product.
    """
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated] # Ensures only logged-in users can write a review

    def perform_create(self, serializer):
        # We find the product using the primary key ('pk') from the URL
        product = Product.objects.get(pk=self.kwargs['pk'])
        # We automatically assign the current logged-in user and the fetched product
        # to the new review before saving it. This is secure.
        serializer.save(user=self.request.user, product=product)

# --- Admin Panel Views (Unchanged) ---

class AdminProductListView(generics.ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]

class AdminProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]

class GenerateDescriptionView(APIView):
    permission_classes = [IsAdminUser]
    def post(self, request, *args, **kwargs):
        product_name = request.data.get('name')
        keywords = request.data.get('keywords', [])
        if not product_name:
            return Response({"error": "Product name is required."}, status=400)
        description = generate_product_description(product_name, keywords)
        if "Error:" in description:
            return Response({"error": description}, status=500)
        return Response({"description": description})
    
class AdminReviewListView(generics.ListAPIView):
    """
    Admin view to list all reviews, with a filter for approval status.
    This is where the AI moderation result will be displayed.
    """
    serializer_class = ReviewSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        # By default, show only reviews that are NOT yet approved.
        return Review.objects.filter(is_approved=False).order_by('created_at')

class AdminReviewDetailView(generics.UpdateAPIView, generics.DestroyAPIView):
    """
    Admin view to update (approve) or delete a review.
    """
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer # We can reuse the serializer
    permission_classes = [IsAdminUser]

    def update(self, request, *args, **kwargs):
        # This custom update method is specifically for "approving" a review.
        instance = self.get_object()
        instance.is_approved = True
        instance.save()
        return Response(self.get_serializer(instance).data)