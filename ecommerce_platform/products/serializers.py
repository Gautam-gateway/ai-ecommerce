from rest_framework import serializers
from .models import Product, Category, Review  
from users.serializers import UserSerializer    
from ecommerce_platform.ai_services import moderate_text

class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    # --- ADD THIS NEW FIELD ---
    # This field will not be in the database, it will be computed on the fly.
    moderation_result = serializers.SerializerMethodField()

    class Meta:
        model = Review
        # --- ADD the new field to the list ---
        fields = ['id', 'user', 'rating', 'comment', 'created_at', 'is_approved', 'moderation_result']
        read_only_fields = ['id', 'user', 'created_at', 'is_approved', 'moderation_result']

    def get_moderation_result(self, obj):
        """
        When this serializer is called by an admin view, it will run the AI moderation.
        """
        # To avoid running the AI on every request, you could cache this result.
        # For now, we will run it every time for simplicity.
        return moderate_text(obj.comment)

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class ProductSerializer(serializers.ModelSerializer):
    """
    Serializes Product data, now including its approved reviews.
    """
    category_name = serializers.CharField(source='category.name', read_only=True)
    reviews = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price', 'category', 'category_name', 'image', 'stock', 'created_at', 'reviews', 'predicted_demand', 'demand_insight' ]

    def get_reviews(self, obj):
        approved_reviews = obj.reviews.filter(is_approved=True)
        return ReviewSerializer(approved_reviews, many=True).data