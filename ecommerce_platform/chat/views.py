from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
# --- THIS IS THE FIX ---
# We need to import IsAdminUser to use it as a permission class.
from rest_framework.permissions import IsAdminUser
from .models import ChatRoom, Message
from .serializers import ChatRoomSerializer, MessageSerializer

# --- Customer-Facing Views (These remain the same) ---
class ChatRoomListView(generics.ListCreateAPIView):
    queryset = ChatRoom.objects.all()
    serializer_class = ChatRoomSerializer
    permission_classes = [IsAuthenticated]

class MessageListView(generics.ListAPIView):
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        room_id = self.kwargs['room_id']
        return Message.objects.filter(room_id=room_id)


# --- NEW Admin Panel Views ---
class AdminChatRoomListView(generics.ListAPIView):
    """
    Admin view to list all chat rooms.
    """
    queryset = ChatRoom.objects.all().order_by('-created_at')
    serializer_class = ChatRoomSerializer
    permission_classes = [IsAdminUser] # This ensures only staff can access this view

class AdminMessageListView(generics.ListAPIView):
    """
    Admin view to list all messages for a specific room by its name.
    """
    serializer_class = MessageSerializer
    permission_classes = [IsAdminUser] # This ensures only staff can access this view
    
    def get_queryset(self):
        # The room_name (e.g., "support") will be passed in the URL
        room_name = self.kwargs['room_name']
        return Message.objects.filter(room__name=room_name).order_by('timestamp')