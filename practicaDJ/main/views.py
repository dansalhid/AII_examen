from django.shortcuts import render
from main.recommendations import *
from main.models import *
from django.conf import settings
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from practicaDJ.main.forms import PeliculaForm, UserForm

def index(request): 
    return render(request,'index.html')

def populateDB(request):
    populate_database() 
    return render(request, 'populate.html')

def loadRS(request):
    load_similarities()
    return render(request,'loadRS.html')

def peliculas_por_generos(request):
    if request.method == 'POST':
        form = PeliculaForm(request.POST)
        if form.is_valid():
            pelicula_id = form.cleaned_data['id']
            generos = get_generos_by_pelicula(pelicula_id)
            return render(request, 'peliculas_por_generos.html', {'pelicula': pelicula_id, 'genres': generos})
    else:
        form = PeliculaForm()
    return render(request, 'peliculas_por_generos.html', {'form': form})

def get_generos_by_pelicula(pelicula_id):
    try:
        pelicula = Pelicula.objects.get(id=pelicula_id)
        generos = pelicula.generos.all()
        return generos
    except Pelicula.DoesNotExist:
        return []
  
def peliculas_mas_puntuadas(request):
    form = UserForm(request.GET, request.FILES)
    if form.is_valid():
        user = form.cleaned_data['id']
        user_peliculas = Puntuacion.objects.filter(
            usuario=user
        ).order_by('-puntuacion')[:2]
        params = {'form': form, 'user_peliculas': user_peliculas}
    else:
        params = {'form': UserForm()}
    return render(request, 'peliculas_mas_puntuadas.html', params)