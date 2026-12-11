
# encoding:utf-8

from main.models import Usuario, Genero, Pelicula, Puntuacion
import csv
import os

path = "data"


def populate():
    delete_tables()
    m = populate_movies()
    u = populate_users()
    populate_ratings(u, m)

    print('Finished database population')


def delete_tables():
    print('Deleting previous data...')
    Puntuacion.objects.all().delete()
    Pelicula.objects.all().delete()
    Genero.objects.all().delete()
    Usuario.objects.all().delete()

def populate_movies():
    print('Populating movies...')
    movies = {}
    genres = set()
    dict_genres_movies = {}

    file = open(os.path.join(path, 'movies2.csv'),
                'r', encoding='utf-8-sig', newline='')

    reader = csv.reader(file)

    for line in reader:
        if len(line) != 5:
            continue
        movie_id = int(line[0])
        movies[movie_id] = Pelicula(idPelicula=movie_id, titulo=line[1], director=line[2] if line[2] else None, idIMDB=line[3])
        movie_genres = [g.strip() for g in line[4].split(',') if g.strip()]
        dict_genres_movies[movie_id] = movie_genres
        for genre in movie_genres:
            genres.add(genre)
    file.close()

    lista_generos = []
    for genre in genres:
        lista_generos.append(Genero(nombre=genre))

    Genero.objects.bulk_create(lista_generos)

    Pelicula.objects.bulk_create(movies.values())

    dict_genres = {}
    for genre in Genero.objects.all():
        dict_genres[genre.nombre] = genre

    dict_movies = {}
    for movie in Pelicula.objects.all():
        dict_movies[movie.idPelicula] = movie

    for movie_id, movie_genres in dict_genres_movies.items():
        lista_aux = []
        for genre in movie_genres:
            lista_aux.append(dict_genres[genre])
        dict_movies[movie_id].generos.set(lista_aux)

    print(str(len(movies)) + ' movies inserted.')
    print(str(len(genres)) + ' genres inserted.')

    return dict_movies


def populate_users():
    print('Populating users...')
    users = set()
    file = open(os.path.join(path, 'ratings.csv'), 'r', encoding='utf-8-sig', newline='')

    reader = csv.reader(file, delimiter=';')

    for line in reader:
        if len(line) != 3:
            continue
        users.add(int(line[0]))
    file.close()

    lista_usuarios = []
    for user_id in users:
        lista_usuarios.append(Usuario(idUsuario=user_id))
    Usuario.objects.bulk_create(lista_usuarios)

    dict_users = {}
    for user in Usuario.objects.all():
        dict_users[user.idUsuario] = user
    print(str(len(users)) + ' users inserted.')
    return dict_users


def populate_ratings(u, m):
    print('Populating ratings...')

    elements = []
    descartadas = 0

    puntuaciones_validas = [10, 15, 20, 25, 30, 35, 40, 45, 50]

    file = open(os.path.join(path, 'ratings.csv'),
                'r', encoding='utf-8-sig', newline='')

    reader = csv.reader(file, delimiter=';')
    for line in reader:
        if len(line) != 3:
            continue
        user_id = int(line[0])
        movie_id = int(line[1])
        rating = int(line[2])

        if rating not in puntuaciones_validas:
            descartadas += 1
            continue

        elements.append(Puntuacion(usuario=u[user_id], pelicula=m[movie_id], puntuacion=rating))
    file.close()

    Puntuacion.objects.bulk_create(elements, batch_size=5000)

    print(str(len(elements)) + ' ratings inserted.')
    print(str(descartadas) + ' ratings discarded.')
