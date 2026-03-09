import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import core_game.routing  # Import your new routing file

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'my_game_project.settings')

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(
            core_game.routing.websocket_urlpatterns
        )
    ),
})