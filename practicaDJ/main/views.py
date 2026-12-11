#encoding:utf-8
from main.models import Pelicula, Puntuacion
from main.forms import GeneroForm, PeliculaForm
from django.shortcuts import render
from itertools import groupby
import shelve
from main.recommendations import load_similarities, most_rated_movies, recommend_users
from main.populateDB import populate
from django.db.models import Count
from main.forms import UserForm


def index(request):
    return render(request, 'index.html')


def populateDB(request):
    populate()
    return render(request, 'populate.html')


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
    peliculas = Pelicula.objects.annotate(count=Count('puntuaciones_usuario')).order_by('-count')[:2]
    resultados = []
    with shelve.open('dataRS.dat', flag='r') as shelf:
        ItemsPrefs = shelf['ItemsPrefs']
        for pelicula in peliculas:
            similares = ItemsPrefs.get(pelicula.idPelicula, {})
            similares = sorted(similares.items(), key=lambda x: x[1], reverse=True)[:5]
            peliculas_similares = []
            for id, sim in similares:
                otra = Pelicula.objects.filter(idPelicula=id).first()
                if otra:
                    peliculas_similares.append((otra, sim))
            resultados.append(( pelicula, pelicula.count, peliculas_similares))
    params = {'resultados': resultados}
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