from rest_framework import serializers
from .models import ChatRoom, Message
# --- THIS IS THE FIX ---
# We need to import the UserSerializer to use it for participants.
from users.serializers import UserSerializer

class MessageSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Message
        fields = ['id', 'user', 'username', 'content', 'timestamp']

class ChatRoomSerializer(serializers.ModelSerializer):
    # This serializer now includes the full user objects for all participants.
    participants = UserSerializer(many=True, read_only=True)
    # It also includes the most recent message in that room.
    recent_message = MessageSerializer(read_only=True, source='messages.last')
    
    class Meta:
        model = ChatRoom
        fields = ['id', 'name', 'participants', 'recent_message', 'created_at']