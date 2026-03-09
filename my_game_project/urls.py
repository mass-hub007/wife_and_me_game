from django.contrib import admin
from django.urls import path
from core_game.views import game_room

urlpatterns = [
    path('admin/', admin.site.urls),
    path('play/', game_room),
]