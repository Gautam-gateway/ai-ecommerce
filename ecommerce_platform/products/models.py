# In products/models.py
from django.db import models
from django.conf import settings 
from django.core.validators import MinValueValidator, MaxValueValidator 

class Category(models.Model):
    # ... (this model is unchanged)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.name

class Product(models.Model):
    # ... (keep all existing fields: name, description, price, etc...)
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='products/', blank=True)
    stock = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    embedding = models.JSONField(null=True, blank=True)
    
    # --- ADD THESE TWO NEW FIELDS ---
    # To store the AI's numerical prediction (e.g., "50 units")
    predicted_demand = models.IntegerField(null=True, blank=True)
    # To store the AI's text insight (e.g., "Demand is trending upwards")
    demand_insight = models.TextField(blank=True)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return self.name
    

class Review(models.Model):
    product = models.ForeignKey(Product, related_name='reviews', on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    is_approved = models.BooleanField(default=False) # Reviews are not public until approved
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # A user can only write one review per product
        unique_together = ('product', 'user')
        ordering = ['-created_at']

    def __str__(self):
        return f'Review by {self.user.username} for {self.product.name}'