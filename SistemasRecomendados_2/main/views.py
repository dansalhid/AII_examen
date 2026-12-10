import shelve

from django.http import HttpResponseRedirect

from django.conf import settings
from django.shortcuts import get_list_or_404, render, get_object_or_404
from collections import Counter
from .models import Usuario, Artista, UsuarioArtista, UsuarioEtiquetaArtista
from .forms import UserForm, ArtistForm
from .recommendation_contenidos import *
from .populateDB import populate as cargar_base_datos
from .recommendation_contenidos import *
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required

def loadRS(request):
    load_similarities()
    return render(request, 'loadRS.html')

def index(request):
    return render(request, 'index.html')

def populate_database(request):
    cargar_base_datos()
    return render(request, 'populate.html')

def artistas_mas_escuchados(request):
    form = UserForm(request.GET, request.FILES)
    if form.is_valid():
        user = form.cleaned_data['id']
        user_artists = UsuarioArtista.objects.filter(usuario=user).order_by('-tiempoEscucha')[:5]
        params = {'form': form, 'user_artists': user_artists}
    else:
        params = {'form': UserForm()}
    return render(request, 'artistasMasEscuchados.html', params)

def etiquetas_mas_frecuentes(request):
    form = ArtistForm(request.GET, request.FILES)
    if form.is_valid():
        artist = form.cleaned_data['id']
        tags = []
        for elem in get_list_or_404(UsuarioEtiquetaArtista, artista=artist):
            tags.append(elem.etiqueta.tagValue)
        params = {'form': form, 'artist_tags': tags}
    else:
        params = {'form': ArtistForm()}
    return render(request, 'etiquetasMasFrecuentes.html', params)

def recomendar_artistas_usuarios(request):
    formulario = ArtistForm()
    items = None
    pelicula = None
    
    if request.method=='POST':
        form = ArtistForm(request.POST)
        if form.is_valid():
            idA = form.cleaned_data['id']
            artist = get_object_or_404(Artista, pk=idA)
            shelf = shelve.open("dataRS.dat")
            Prefs = shelf['ItemsPrefs']
            shelf.close()
            rankings = getRecommendations(Prefs,int(idA))
            recomendadas = rankings[:3]
            usuarios = []
            puntuaciones = []
            for re in recomendadas:
                usuarios.append(Artista.objects.get(pk=re[1]))
                puntuaciones.append(re[0])
            items= zip(usuarios,puntuaciones)
            
    return render(request, 'recomendar_usuarios_peliculas.html', {'formulario':formulario, 'items':items, 'pelicula':pelicula, 'STATIC_URL':settings.STATIC_URL})

def index(request):
    return render(request, 'index.html',{'STATIC_URL':settings.STATIC_URL})


def ingresar(request):
    formulario = AuthenticationForm()
    if request.method=='POST':
        formulario = AuthenticationForm(request.POST)
        usuario=request.POST['username']
        clave=request.POST['password']
        acceso=authenticate(username=usuario,password=clave)
        if acceso is not None:
            if acceso.is_active:
                login(request, acceso)
                return (HttpResponseRedirect('/populate'))
            else:
                return render(request, 'mensaje_error.html',{'error':"USUARIO NO ACTIVO",'STATIC_URL':settings.STATIC_URL})
        else:
            return render(request, 'mensaje_error.html',{'error':"USUARIO O CONTRASEÑA INCORRECTOS",'STATIC_URL':settings.STATIC_URL})
                     
    return render(request, 'ingresar.html', {'formulario':formulario, 'STATIC_URL':settings.STATIC_URL})
