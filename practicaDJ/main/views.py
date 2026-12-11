#encoding:utf-8
from main.models import Pelicula, Puntuacion
from main.forms import ConfirmacionForm, GeneroForm, PeliculaForm
from django.shortcuts import render
from itertools import groupby
import shelve
from main.recommendations import load_similarities, most_rated_movies, recommend_users
from main.populateDB import populate


def index(request):
    return render(request, 'index.html')


def populateDB(request):
    form = ConfirmacionForm(request.POST if request.method == 'POST' else None)
    if form.is_valid():
        populate()
        with shelve.open('dataRS.dat', flag='n'):
            pass
        params = {'form': form,
                  'num_peliculas': Pelicula.objects.count(),
                  'num_puntuaciones': Puntuacion.objects.count()}
    else:
        params = {'form': form}
    return render(request, 'populate.html', params)


def loadRS(request):
    load_similarities()
    return render(request, 'loadRS.html')



def peliculas_por_generos(request):
    form = GeneroForm(request.GET or None)

    if form.is_valid():
        genero = form.cleaned_data['genero']

        peliculas = Pelicula.objects.filter(
            generos=genero
        ).order_by('director', 'titulo').prefetch_related('generos')

        grupos = [
            (director, list(items))
            for director, items in groupby(
                peliculas,
                key=lambda p: p.director
            )
        ]

        params = {
            'form': form,
            'grupos': grupos,
            'genero': genero
        }

    else:
        params = {'form': form}

    return render(request, 'peliculas_por_generos.html', params)



def peliculas_mas_puntuadas(request):
    try:
        params = {'peliculas': most_rated_movies()}
    except KeyError:
        params = {'error': 'Primero debes cargar el sistema de recomendacion.'}
    return render(request, 'peliculas_mas_puntuadas.html', params)


def recomendarUsuario(request):
    form = PeliculaForm(request.GET or None)
    params = {'form': form}
    if form.is_valid():
        titulo = form.cleaned_data['titulo']
        peliculas = Pelicula.objects.filter(titulo__iexact=titulo)
        if not peliculas.exists():
            params['error'] = 'No existe ninguna pelicula con ese titulo.'
        elif peliculas.count() > 1:
            params['error'] = 'Hay varias peliculas con ese titulo.'
        else:
            pelicula = peliculas.first()
            params['pelicula'] = pelicula
            try:
                params['usuarios'] = recommend_users(pelicula.idPelicula)
            except KeyError:
                params['error'] = 'Primero debes cargar el sistema de recomendacion.'
    return render(request, 'recomendar_usuarios.html', params)