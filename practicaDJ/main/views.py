from django.shortcuts import render
from main.recommendations import *
from main.models import *
from django.conf import settings
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from practicaDJ.main.forms import PeliculaForm

def index(request): 
    return render(request,'index.html')

def populateDB(request):
    populate_database() 
    return render(request, 'populate.html')

def loadRS(request):
    load_similarities()
    return render(request,'loadRS.html')


e)	(1.5 puntos) RECOMENDAR USUARIOS. Muestre un formulario para introducir una película (Título de la película), le recomiende dos usuarios que no la hayan puntuado (idUsuario y puntuación de la recomendación), usando un sistema de recomendación Basado en Usuarios. 
def recomendar_usuarios(request):
    if request.method == 'POST':
        form = PeliculaForm(request.POST)
        if form.is_valid():
            pelicula_id = form.cleaned_data['id']
            users = recommend_users(pelicula_id)
            return render(request, 'recomendar_usuarios.html', {'form': form, 'users': users})