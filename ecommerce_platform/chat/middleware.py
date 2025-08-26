from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from rest_framework.authtoken.models import Token
from urllib.parse import parse_qs

@database_sync_to_async
def get_user_from_token(token_key):
    """
    Retrieves a user from the database based on their authentication token.
    """
    try:
        token = Token.objects.get(key=token_key)
        return token.user
    except Token.DoesNotExist:
        return AnonymousUser()

class TokenAuthMiddleware:
    """
    Custom WebSocket middleware to authenticate users via a token in the query string.
    """
    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        # scope['query_string'] is a byte string, so we need to decode it.
        query_string = scope.get("query_string", b"").decode("utf-8")
        query_params = parse_qs(query_string)
        
        # Get the token from the query parameters.
        # .get('token', [None]) returns a list, so we take the first element.
        token_key = query_params.get("token", [None])[0]

        if token_key:
            # If a token is provided, fetch the user.
            scope["user"] = await get_user_from_token(token_key)
        else:
            # If no token, the user is anonymous.
            scope["user"] = AnonymousUser()

        # Continue processing the connection with the (potentially updated) scope.
        return await self.inner(scope, receive, send)