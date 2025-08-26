# ecommerce_platform/products/recommendations.py

import numpy as np
from .models import Product

def cosine_similarity(vec1, vec2):
    """Calculates the cosine similarity between two vectors."""
    vec1 = np.array(vec1)
    vec2 = np.array(vec2)
    dot_product = np.dot(vec1, vec2)
    norm_vec1 = np.linalg.norm(vec1)
    norm_vec2 = np.linalg.norm(vec2)
    
    # Avoid division by zero
    if norm_vec1 == 0 or norm_vec2 == 0:
        return 0.0
        
    return dot_product / (norm_vec1 * norm_vec2)

def get_product_recommendations(product_id, num_recommendations=4):
    """
    Finds and returns a list of the most similar products.
    """
    try:
        # Get the target product and its embedding
        target_product = Product.objects.get(id=product_id)
        if not target_product.embedding:
            return Product.objects.none() # Return empty if no embedding
            
        target_embedding = target_product.embedding
        
        # Get all other products that have an embedding
        all_other_products = Product.objects.exclude(id=product_id).filter(embedding__isnull=False)
        
        # Calculate similarity for each product
        similarities = []
        for product in all_other_products:
            sim = cosine_similarity(target_embedding, product.embedding)
            similarities.append((product, sim))
            
        # Sort by similarity in descending order
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # Get the top N recommended product IDs
        recommended_product_ids = [product.id for product, sim in similarities[:num_recommendations]]
        
        # Return the actual product objects
        return Product.objects.filter(id__in=recommended_product_ids)
        
    except Product.DoesNotExist:
        return Product.objects.none() # Return empty queryset if product not found