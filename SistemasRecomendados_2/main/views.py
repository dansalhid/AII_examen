from main.models import UserArtist, UserTagArtist
from main.forms import UserForm, ArtistForm
from django.shortcuts import render, get_list_or_404
from collections import Counter
from main.recommendation_contenidos import recommend_artists, load_similarities
from main.populateDB import populate_database

def loadRS(request):
    load_similarities()
    return render(request, 'loadRS.html')

def index(request):
    return render(request, 'index.html')

def populate_database(request):
    populate_database()
    return render(request, 'populate.html')

def artistas_mas_escuchados(request):
    form = UserForm(request.GET, request.FILES)
    if form.is_valid():
        user = form.cleaned_data['id']
        user_artists = UserArtist.objects.filter(user=user).order_by('-listen_time')[:5]
        params = {'form': form, 'user_artists': user_artists}
    else:
        params = {'form': UserForm()}
    return render(request, 'artistasMasEscuchados.html', params)

def etiquetas_mas_frecuentes(request):
    form = ArtistForm(request.GET, request.FILES)
    if form.is_valid():
        artist = form.cleaned_data['id']
        artist_tags = UserTagArtist.objects.filter(artist=artist).order_by('-frecquency')[:10]
        params = {'form': form, 'artist_tags': artist_tags}
    else:
        params = {'form': ArtistForm()}
    return render(request, 'etiquetasMasFrecuentes.html')