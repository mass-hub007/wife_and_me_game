from django.shortcuts import render

def game_room(request):
    return render(request, 'core_game/index.html')