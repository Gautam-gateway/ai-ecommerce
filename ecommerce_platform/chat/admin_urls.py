# ecommerce_platform/chat/admin_urls.py

from django.urls import path
from .views import AdminChatRoomListView, AdminMessageListView

urlpatterns = [
    # Matches '/api/admin/chat/rooms/'
    path('chat/rooms/', AdminChatRoomListView.as_view(), name='admin-chatroom-list'),
    
    # Matches '/api/admin/chat/rooms/<str:room_name>/'
    path('chat/rooms/<str:room_name>/', AdminMessageListView.as_view(), name='admin-message-list'),
]