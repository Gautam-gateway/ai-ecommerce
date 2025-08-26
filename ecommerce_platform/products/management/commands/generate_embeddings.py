from django.core.management.base import BaseCommand
from products.models import Product
from sentence_transformers import SentenceTransformer
import numpy as np

# This is the name of the free, high-quality model we will use.
# The first time this script is run, it will be downloaded automatically.
MODEL_NAME = 'all-MiniLM-L6-v2'

class Command(BaseCommand):
    help = 'Generates sentence embeddings for all products in the database'

    def handle(self, *args, **kwargs):
        self.stdout.write("Loading sentence transformer model...")
        try:
            model = SentenceTransformer(MODEL_NAME)
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Failed to load model: {e}"))
            self.stdout.write(self.style.WARNING("Please ensure you have an internet connection and have run 'pip install sentence-transformers'."))
            return

        self.stdout.write("Model loaded successfully. Fetching products...")

        products = Product.objects.all()
        product_count = products.count()

        if product_count == 0:
            self.stdout.write(self.style.WARNING("No products found in the database. Exiting."))
            return
            
        self.stdout.write(f"Found {product_count} products. Generating embeddings...")

        for index, product in enumerate(products):
            # We create a combined text from the name and description for better context.
            text_to_embed = f"{product.name}. {product.description}"
            
            # Generate the embedding using the AI model.
            embedding = model.encode(text_to_embed)
            
            # The embedding is a NumPy array. We convert it to a standard Python list to store in the JSONField.
            product.embedding = embedding.tolist()
            
            # Save the updated product instance to the database.
            product.save(update_fields=['embedding'])
            
            # Print progress to the console.
            self.stdout.write(f"({index + 1}/{product_count}) Generated embedding for '{product.name}'")

        self.stdout.write(self.style.SUCCESS("Successfully generated and saved embeddings for all products."))