from django.urls import path, re_path
from .consumers import NotificationConsumer, ChatConsumer
from chat import consumers

websocket_urlpatterns = [
    path('ws/notifications/', NotificationConsumer.as_asgi()),
    re_path(r'ws/chat/(?P<room_id>\w+)/$', consumers.ChatConsumer.as_asgi()),
]