import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import ChatRoom, Message
from django.contrib.auth import get_user_model

# --- THIS IS THE NEW IMPORT ---
# We import our AI function to generate chatbot responses.
from ecommerce_platform.ai_services import get_chatbot_response

User = get_user_model()

class ChatConsumer(AsyncWebsocketConsumer):
    """
    This consumer handles WebSocket connections for the chat rooms.
    """
    async def connect(self):
        self.user = self.scope['user']

        if not self.user.is_authenticated:
            await self.close()
            return

        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'chat_{self.room_name}'

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        """
        This method is called when a message is received from the WebSocket.
        It now contains special logic for the 'support' room.
        """
        text_data_json = json.loads(text_data)
        message = text_data_json['message']
        username = self.user.username

        # --- UPDATED AI CHATBOT LOGIC ---
        if self.room_name == 'support':
            # 1. Save the user's message to the database first.
            await self.save_message(self.user, self.room_name, message)
            
            # 2. FIRST, display the user's message in the chat
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': message,
                    'username': username  # Show the actual user's name
                }
            )
            
            # 3. Call our AI service to get an intelligent response.
            # We must wrap the synchronous 'get_chatbot_response' function
            # in 'database_sync_to_async' to run it in a separate thread
            # without blocking the main async event loop.
            bot_response_text = await database_sync_to_async(get_chatbot_response)(message, self.user)
            
            # 4. Save the bot's response to the database
            await self.save_bot_message(self.room_name, bot_response_text)

            # 5. THEN, broadcast the AI's response back to the room group.
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': bot_response_text,
                    'username': 'Support Bot'
                }
            )
        else:
            # Original logic for all other chat rooms.
            await self.save_message(self.user, self.room_name, message)
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': message,
                    'username': username
                }
            )
        # --- END OF NEW LOGIC ---

    async def chat_message(self, event):
        message = event['message']
        username = event['username']
        await self.send(text_data=json.dumps({
            'message': message,
            'username': username
        }))

    @database_sync_to_async
    def save_message(self, user, room_name, message):
        room, _ = ChatRoom.objects.get_or_create(name=room_name)
        if user not in room.participants.all():
            room.participants.add(user)
        Message.objects.create(user=user, room=room, content=message)
    
    @database_sync_to_async
    def save_bot_message(self, room_name, message):
        """
        Saves a message from the bot. We need a way to represent the bot as a user.
        For simplicity, we'll get or create a dedicated 'bot' user.
        """
        # Find or create a user for the bot
        bot_user, _ = User.objects.get_or_create(
            username='SupportBot', 
            defaults={'first_name': 'Support', 'last_name': 'Bot', 'is_staff': True}
        )
        room, _ = ChatRoom.objects.get_or_create(name=room_name)
        Message.objects.create(user=bot_user, room=room, content=message)