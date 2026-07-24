"""
ASGI config for Plannex project.

Exposes the ASGI callable as a module-level variable named ``application``.
Handles both HTTP and WebSocket (Django Channels) traffic.
"""

import os

# Must be set BEFORE importing anything that reads Django settings
# (get_asgi_application, chat.routing -> consumers, etc.).
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Plannex.settings")

from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application

django_asgi_app = get_asgi_application()

from chat.routing import websocket_urlpatterns

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": URLRouter(websocket_urlpatterns),
})
