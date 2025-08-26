import requests
from django.conf import settings
from orders.models import Order
from products.models import Product
import re

# Using GPT-2 - a reliable, publicly available text generation model
MODEL_API_URL = "https://api-inference.huggingface.co/models/gpt2"

# We prepare the authorization headers using the secret token from our settings.
headers = {
    "Authorization": f"Bearer {settings.HUGGING_FACE_API_TOKEN}"
}

def query_huggingface_api(payload):
    """
    A generic function to send a request to the Hugging Face model API.
    """
    response = requests.post(MODEL_API_URL, headers=headers, json=payload)
    if response.status_code != 200:
        # If the API returns an error, we raise an exception to handle it.
        raise Exception(f"Hugging Face API request failed with status {response.status_code}: {response.text}")
    return response.json()

def get_user_orders(user):
    """
    Get user's recent orders for context
    """
    try:
        orders = Order.objects.filter(user=user).order_by('-created_at')[:5]
        return orders
    except:
        return []

def get_order_details(order_number, user):
    """
    Get specific order details by order number
    """
    try:
        order = Order.objects.get(id=order_number, user=user)
        return order
    except Order.DoesNotExist:
        return None

def get_available_products():
    """
    Get list of available products on the website
    """
    try:
        products = Product.objects.all()[:10]  # Get first 10 products
        return products
    except:
        return []

def extract_order_number(message):
    """
    Extract order number from user message
    """
    # Look for patterns like "order 123", "#123", "order number 123"
    patterns = [
        r'order\s*#?(\d+)',
        r'#(\d+)',
        r'number\s*#?(\d+)',
        r'\b(\d{1,6})\b'  # Any number between 1-6 digits
    ]
    
    for pattern in patterns:
        match = re.search(pattern, message.lower())
        if match:
            return match.group(1)
    return None

def create_intelligent_response(user_message, user, conversation_history=[]):
    """
    Create an intelligent response based on user context and message analysis
    """
    user_message_lower = user_message.lower()
    
    # Check if user is asking about a specific order
    order_number = extract_order_number(user_message)
    if order_number:
        order = get_order_details(order_number, user)
        if order:
            order_items = []
            total_amount = 0
            for item in order.items.all():
                order_items.append(f"   • {item.product.name} (Qty: {item.quantity}) - ${item.price}")
                total_amount += float(item.price * item.quantity)
            
            items_text = "\n".join(order_items)
            status_emoji = "✅" if order.status == "delivered" else "📦" if order.status == "processing" else "🚚"
            
            return f"""Order Details for #{order.id}:
            
📅 Order Date: {order.created_at.strftime('%B %d, %Y')}
💰 Total Amount: ${total_amount:.2f}
{status_emoji} Status: {order.status.title()}

Items Ordered:
{items_text}

Need to cancel or modify this order? Please contact our support team at +91 9876543210"""
        else:
            return f"I couldn't find order #{order_number} in your account. Please double-check the order number or contact our support team at +91 9876543210"

    # Order cancellation or modification requests
    if any(word in user_message_lower for word in ['cancel', 'modify', 'change', 'update order']):
        return """I understand you want to make changes to your order. Unfortunately, I cannot cancel or modify orders directly.

Please contact our support team for assistance:
📞 Phone: +91 9876543210
📧 Email: support@ourstore.com
⏰ Available: 9 AM - 6 PM (Mon-Sat)

They can help you with:
• Order cancellations
• Address changes
• Item modifications
• Delivery reschedules"""

    # Check for order-related queries
    if any(word in user_message_lower for word in ['order', 'orders', 'purchase', 'bought']):
        recent_orders = get_user_orders(user)
        if recent_orders:
            order_list = []
            for order in recent_orders:
                status_emoji = "✅" if order.status == "delivered" else "📦" if order.status == "processing" else "🚚"
                order_list.append(f"   • Order #{order.id} - ${order.total_amount} ({order.created_at.strftime('%b %d')}) {status_emoji}")
            
            orders_text = "\n".join(order_list)
            return f"""Your Recent Orders:

{orders_text}

To see detailed information, just say "Show me order #123" (replace with your order number)"""
        else:
            return "You don't have any orders yet. Would you like to explore our products? I can show you what's available!"

    # Product inquiries and recommendations
    if any(word in user_message_lower for word in ['products', 'what do you sell', 'available', 'catalog', 'items']):
        products = get_available_products()
        if products:
            product_list = []
            for product in products:
                price_text = f"${product.price}" if hasattr(product, 'price') else "Price varies"
                product_list.append(f"   • {product.name} - {price_text}")
            
            products_text = "\n".join(product_list)
            return f"""Our Popular Products:

{products_text}

Want to see more products or need specific recommendations? Just tell me what you're looking for!"""
        else:
            return "We have a wide variety of products available! Please visit our product catalog or tell me what you're looking for, and I'll help you find it."

    # Shopping guidance
    if any(word in user_message_lower for word in ['shop', 'buy', 'purchase', 'how to order']):
        return """Shopping Made Easy - Here's How:

🛍️ BROWSE PRODUCTS:
   • Visit our product catalog
   • Use search bar for specific items
   • Filter by price, category, or ratings

🛒 ADD TO CART:
   • Click "Add to Cart" on any product
   • Choose quantity and options
   • Review items in your cart

💳 CHECKOUT:
   • Click "Proceed to Checkout"
   • Enter shipping address
   • Choose payment method (Card/UPI/Wallet)
   • Confirm and place order

📧 After ordering, you'll get confirmation via email with tracking info!

Need help finding something specific?"""

    # Shipping and delivery
    if any(word in user_message_lower for word in ['shipping', 'delivery', 'track', 'when will', 'how long']):
        return """Shipping & Delivery Information:

📦 DELIVERY OPTIONS:
   • Standard Delivery: 3-5 business days
   • Express Shipping: 1-2 business days
   • Same Day Delivery: Available in select cities

💰 SHIPPING COSTS:
   • FREE shipping on orders ₹500+
   • Standard: ₹50
   • Express: ₹150

📱 TRACK YOUR ORDER:
   • Check "My Orders" section
   • Use tracking number sent via SMS/Email
   • Get real-time updates

For urgent deliveries or special requests, call +91 9876543210"""

    # Returns and refunds
    if any(word in user_message_lower for word in ['return', 'refund', 'exchange', 'not satisfied']):
        return """Returns & Refunds Policy:

✅ EASY RETURNS:
   • 30-day return window from delivery
   • Items must be unused with original packaging
   • Original receipt/order number required

🔄 HOW TO RETURN:
   1. Go to "My Orders" section
   2. Select the order
   3. Click "Return Item"
   4. Choose pickup or drop-off

💰 REFUND TIMELINE:
   • Refunds processed in 3-5 business days
   • Money returned to original payment method
   • Instant refund for wallet payments

For faster processing, contact support: +91 9876543210"""

    # Payment issues
    if any(word in user_message_lower for word in ['payment', 'pay', 'failed', 'transaction', 'money deducted']):
        return """Payment Help:

💳 ACCEPTED PAYMENTS:
   • Credit/Debit Cards (Visa, MasterCard, RuPay)
   • UPI (GPay, PhonePe, Paytm)
   • Net Banking
   • Digital Wallets

❌ PAYMENT FAILED?
   • Check internet connection
   • Verify card details and balance
   • Try different payment method
   • Clear browser cache

💸 MONEY DEDUCTED BUT ORDER FAILED?
   Don't worry! Refund will be processed automatically within 2-3 business days.

Still facing issues? Call +91 9876543210 immediately!"""

    # Account and platform help
    if any(word in user_message_lower for word in ['account', 'login', 'password', 'profile', 'forgot']):
        return """Account Help:

🔐 LOGIN TROUBLES:
   • Use "Forgot Password" on login page
   • Check email for reset link
   • Try different browser or clear cache

👤 MANAGE ACCOUNT:
   • Update Profile: Account Settings > Personal Info
   • Change Password: Account Settings > Security
   • Add Address: Account Settings > Addresses
   • View Orders: My Orders section

📱 MOBILE APP:
   Download our mobile app for faster shopping and exclusive app-only deals!

Need personalized help? Contact +91 9876543210"""

    # Customer service and complaints
    if any(word in user_message_lower for word in ['complaint', 'issue', 'problem', 'not happy', 'disappointed']):
        return """We're Sorry for the Inconvenience!

We take all concerns seriously. Here's how we can help:

📞 IMMEDIATE ASSISTANCE:
   Call: +91 9876543210
   WhatsApp: +91 9876543210
   Email: support@ourstore.com

⏰ SUPPORT HOURS:
   Monday to Saturday: 9 AM - 6 PM
   Sunday: 10 AM - 4 PM

💬 LIVE CHAT:
   Available on our website during business hours

We'll resolve your issue within 24 hours and make sure you're completely satisfied!"""

    # Greetings and general help
    if any(word in user_message_lower for word in ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'help']):
        user_name = user.first_name if user.first_name else user.username
        return f"""Hello {user_name}! 👋 Welcome to our support chat.

I'm here to help you with:

🛍️ SHOPPING: Product recommendations, ordering help
📦 ORDERS: Track orders, order history, delivery status
🔄 RETURNS: Return process, refunds, exchanges
🚚 SHIPPING: Delivery options, tracking, timing
👤 ACCOUNT: Login help, profile updates, passwords
💳 PAYMENTS: Payment options, failed transactions

What can I assist you with today?

For complex issues, call our support team: +91 9876543210"""

    # Real-life scenarios
    if any(phrase in user_message_lower for phrase in ['gift', 'birthday', 'anniversary', 'wedding']):
        return """Gift Shopping Made Special! 🎁

🎀 GIFT OPTIONS:
   • Gift wrapping available (₹50 extra)
   • Personalized gift messages
   • Express delivery for last-minute gifts

💝 POPULAR GIFT CATEGORIES:
   • Electronics & Gadgets
   • Fashion & Accessories  
   • Home & Lifestyle
   • Books & Stationery

📅 SPECIAL OCCASIONS:
   Need it urgently? We offer same-day delivery in select cities!

Want gift recommendations based on occasion and budget? Just tell me more!"""

    if any(phrase in user_message_lower for phrase in ['bulk', 'wholesale', 'business', 'office']):
        return """Bulk Orders & Business Solutions:

🏢 BUSINESS BENEFITS:
   • Special bulk pricing (10+ items)
   • Dedicated account manager
   • Flexible payment terms
   • Priority customer service

📊 BULK DISCOUNTS:
   • 10-50 items: 5% off
   • 50-100 items: 10% off
   • 100+ items: 15% off

For bulk orders and business partnerships:
📞 Call: +91 9876543210 (Ext: 2)
📧 Email: business@ourstore.com"""

    # Default helpful response
    return """I'm your intelligent shopping assistant! Here's what I can help with:

🛍️ SHOPPING ASSISTANCE:
   • Product recommendations
   • Compare prices and features
   • Guide you through ordering

📦 ORDER MANAGEMENT:
   • Check order status and history
   • Track deliveries in real-time
   • Get order details instantly

🤝 CUSTOMER SUPPORT:
   • Returns and refunds
   • Payment assistance
   • Account management

Just ask me anything like:
   • "Show my recent orders"
   • "Help me find a gift under ₹1000"
   • "Track my order #123"
   • "How do I return an item?"

For urgent matters: +91 9876543210"""

def get_chatbot_response(user_message, user, conversation_history=[]):
    """
    Gets an intelligent response from the chatbot with user context.

    Args:
        user_message (str): The latest message from the user.
        user: The user object for context
        conversation_history (list): A list of previous messages for context (optional).

    Returns:
        str: The AI-generated response.
    """
    try:
        # Create intelligent rule-based response
        intelligent_response = create_intelligent_response(user_message, user, conversation_history)
        
        if intelligent_response:
            return intelligent_response
            
        # Fallback to basic AI response
        return "I'm here to help! Ask me about orders, products, shipping, or anything else. For immediate assistance, call +91 9876543210"
    
    except Exception as e:
        print(f"An error occurred while getting chatbot response: {e}")
        return f"""Sorry, I'm experiencing some technical difficulties right now.

For immediate assistance, please contact our support team:
📞 Phone: +91 9876543210
📧 Email: support@ourstore.com
⏰ Hours: 9 AM - 6 PM (Mon-Sat)

We'll be happy to help you with your questions!"""

# Legacy function for product descriptions (unchanged)
def generate_product_description(product_name, keywords=[]):
    """
    Generates an engaging, SEO-friendly product description using an AI model.
    
    Args:
        product_name (str): The name of the product.
        keywords (list): A list of keywords to include for SEO.
        
    Returns:
        str: The AI-generated product description.
    """
    keyword_string = ", ".join(keywords)
    
    prompt = (
        f"You are an expert e-commerce copywriter. "
        f"Write a compelling and SEO-friendly product description for a product named '{product_name}'. "
        f"The description should be approximately 80-120 words long. "
        f"Make sure to naturally include the following keywords: {keyword_string}. "
        f"Do not include the product name in the description itself."
    )

    try:
        api_response = query_huggingface_api({
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 200,
                "temperature": 0.7,
                "return_full_text": False,
            }
        })
        
        generated_text = api_response[0]['generated_text'].strip()
        return generated_text
    
    except Exception as e:
        print(f"An error occurred while generating product description: {e}")
        return "Error: Could not generate description."
    
def moderate_text(text_to_classify):
    """
    Uses a text classification model to check for toxic content.
    Returns the label with the highest score.
    """
    # This is the URL for a model specifically trained for toxicity detection.
    MODERATION_API_URL = "https://api-inference.huggingface.co/models/unitary/toxic-bert"
    
    # We use a different set of headers for this model as it's on a different endpoint.
    headers = {"Authorization": f"Bearer {settings.HUGGING_FACE_API_TOKEN}"}
    
    payload = {"inputs": text_to_classify}
    
    try:
        response = requests.post(MODERATION_API_URL, headers=headers, json=payload, timeout=15)
        if response.status_code != 200:
            raise Exception(f"Moderation API request failed: {response.text}")
        
        result = response.json()
        
        # The result is a list of lists of dictionaries. We need to find the label with the highest score.
        highest_score_label = None
        highest_score = 0
        
        if result and isinstance(result, list) and isinstance(result[0], list):
            for label_data in result[0]:
                if label_data['score'] > highest_score:
                    highest_score = label_data['score']
                    highest_score_label = label_data['label']
        
        # We will return the classification and its confidence score.
        return {"label": highest_score_label, "score": highest_score}

    except Exception as e:
        print(f"An error occurred during text moderation: {e}")
        # Return a neutral result in case of an error.
        return {"label": "unknown", "score": 0}
    
def get_inventory_insight(product_name, monthly_sales_data):
    """
    Analyzes historical sales data for a product and provides a forecast and insight.
    """
    sales_history_text = "\n".join([f"- {month}: {sales} units" for month, sales in monthly_sales_data.items()])
    
    prompt = (
        f"You are an expert inventory management analyst for an e-commerce store.\n"
        f"Analyze the following historical sales data for the product '{product_name}':\n\n"
        f"Historical Monthly Sales:\n{sales_history_text}\n\n"
        f"Based on this data, provide a forecast and a brief insight. "
        f"Your response must be in the following format ONLY:\n"
        f"Forecast: [a single number representing the predicted total sales for the next 30 days]\n"
        f"Insight: [a one-sentence summary of the sales trend, e.g., 'Demand is stable with a slight upward trend.']"
    )

    try:
        api_response = query_huggingface_api({
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 100,
                "temperature": 0.5,
                "return_full_text": False,
            }
        })
        
        response_text = api_response[0]['generated_text'].strip()
        
        forecast_match = re.search(r"Forecast: (\d+)", response_text)
        insight_match = re.search(r"Insight: (.*)", response_text)
        
        predicted_demand = int(forecast_match.group(1)) if forecast_match else 0
        demand_insight = insight_match.group(1).strip() if insight_match else "Could not determine trend."

        return {"predicted_demand": predicted_demand, "demand_insight": demand_insight}

    except Exception as e:
        print(f"An error occurred while getting inventory insight: {e}")
        return {"predicted_demand": None, "demand_insight": "Error during analysis."}