from rest_framework import serializers
from .models import Order, OrderItem
from products.models import Product

class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    
    class Meta:
        model = OrderItem
        # --- THIS IS THE FIX: Add 'cost_price' to the fields list ---
        fields = ['id', 'product', 'product_name', 'quantity', 'price', 'cost_price']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = Order
        fields = ['id', 'user', 'user_email', 'total_amount', 'status', 'items', 'created_at']

class OrderCreateSerializer(serializers.Serializer):
    items = serializers.ListField(child=serializers.DictField())
    
    def create(self, validated_data):
        user = self.context['request'].user
        items_data = validated_data['items']
        
        # --- THIS IS THE NEW VALIDATION LOGIC ---
        # Step 1: Validate stock levels BEFORE creating anything.
        for item_data in items_data:
            product = Product.objects.get(id=item_data['product_id'])
            quantity = item_data['quantity']
            if product.stock < quantity:
                # If any item in the cart has insufficient stock,
                # raise a validation error and stop the entire process.
                raise serializers.ValidationError(
                    f"Not enough stock for {product.name}. "
                    f"Only {product.stock} available, but you requested {quantity}."
                )
        # --- END OF VALIDATION LOGIC ---

        # If we get here, it means all products have sufficient stock.
        # Now we can safely proceed with creating the order.
        
        total_amount = 0
        order_items_to_create = []
        products_to_update = []
        
        for item_data in items_data:
            product = Product.objects.get(id=item_data['product_id'])
            quantity = item_data['quantity']
            
            order_items_to_create.append(OrderItem(
                product=product,
                quantity=quantity,
                price=product.price,
                cost_price=product.cost_price
            ))
            
            # Prepare to update stock (this is now safe to do)
            product.stock -= quantity
            products_to_update.append(product)
            total_amount += product.price * quantity
            
        # Create the main Order object
        order = Order.objects.create(user=user, total_amount=total_amount)
        
        # Associate the order with the items
        for item in order_items_to_create:
            item.order = order
        
        # Save all the new OrderItem objects and update stock levels
        OrderItem.objects.bulk_create(order_items_to_create)
        Product.objects.bulk_update(products_to_update, ['stock'])
        
        return order

class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['status']