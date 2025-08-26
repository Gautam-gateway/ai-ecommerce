# ecommerce_platform/products/management/commands/update_inventory_insights.py

import datetime
from django.core.management.base import BaseCommand
from django.db.models import Sum
from django.utils import timezone
from products.models import Product
from orders.models import OrderItem
from ecommerce_platform.ai_services import get_inventory_insight

class Command(BaseCommand):
    help = 'Generates AI-driven inventory insights for all products based on past sales data'

    def handle(self, *args, **kwargs):
        self.stdout.write("Starting inventory insight generation...")

        products = Product.objects.all()
        product_count = products.count()

        if product_count == 0:
            self.stdout.write(self.style.WARNING("No products found. Exiting."))
            return
            
        self.stdout.write(f"Found {product_count} products. Analyzing sales data...")

        for index, product in enumerate(products):
            # --- 1. GATHER HISTORICAL SALES DATA ---
            # We'll look at sales data from the last 6 months.
            six_months_ago = timezone.now() - datetime.timedelta(days=180)
            
            # Find all order items for this product from the last 6 months
            sales_data = OrderItem.objects.filter(
                product=product,
                order__created_at__gte=six_months_ago
            )

            # Aggregate sales by month
            monthly_sales = {}
            for month_offset in range(6):
                # Go back month by month
                target_month_date = timezone.now() - datetime.timedelta(days=30 * month_offset)
                month_name = target_month_date.strftime('%B %Y')
                
                # Filter sales for that specific month and year
                sales_in_month = sales_data.filter(
                    order__created_at__year=target_month_date.year,
                    order__created_at__month=target_month_date.month
                ).aggregate(total_quantity=Sum('quantity'))
                
                # Get the total quantity, default to 0 if no sales
                total_quantity = sales_in_month.get('total_quantity') or 0
                monthly_sales[month_name] = total_quantity
            
            # Reverse the dictionary so the oldest month is first
            monthly_sales = dict(reversed(list(monthly_sales.items())))

            self.stdout.write(f"({index + 1}/{product_count}) Analyzing '{product.name}'...")
            
            # --- 2. GET AI INSIGHTS ---
            # If there's no sales data, we can't generate an insight
            if all(value == 0 for value in monthly_sales.values()):
                product.demand_insight = "No recent sales data available to generate a forecast."
                product.predicted_demand = 0
            else:
                # Call our AI service with the product name and its sales data
                ai_result = get_inventory_insight(product.name, monthly_sales)
                product.predicted_demand = ai_result.get('predicted_demand')
                product.demand_insight = ai_result.get('demand_insight')

            # --- 3. SAVE THE RESULTS ---
            product.save(update_fields=['predicted_demand', 'demand_insight'])

        self.stdout.write(self.style.SUCCESS("Successfully updated inventory insights for all products."))