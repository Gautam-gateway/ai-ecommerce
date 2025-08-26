from django.urls import path
from .views import UserRegistrationView, CustomAuthToken, UserProfileView

urlpatterns = [
    path('register/', UserRegistrationView.as_view(), name='user-register'),
    path('login/', CustomAuthToken.as_view(), name='user-login'),
    path('profile/', UserProfileView.as_view(), name='user-profile'),
]