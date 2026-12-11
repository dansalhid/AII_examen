#encoding:utf-8
from math import sqrt
import shelve
from main.models import Pelicula, Puntuacion


# Calcula el coeficiente de correlacion de Pearson entre dos usuarios o peliculas.
def sim_pearson(prefs, p1, p2):
    si = [item for item in prefs[p1] if item in prefs[p2]]
    n = len(si)
    if n < 2:
        return 0

    sum1 = sum(prefs[p1][item] for item in si)
    sum2 = sum(prefs[p2][item] for item in si)
    sum1Sq = sum(pow(prefs[p1][item], 2) for item in si)
    sum2Sq = sum(pow(prefs[p2][item], 2) for item in si)
    pSum = sum(prefs[p1][item] * prefs[p2][item] for item in si)

    num = pSum - sum1 * sum2 / n
    den = sqrt(max(0, (sum1Sq - pow(sum1, 2) / n) *
                      (sum2Sq - pow(sum2, 2) / n)))
    if den == 0:
        return 0
    return max(-1, min(1, num / den))


# Invierte el diccionario: pelicula -> usuario -> puntuacion.
def transformPrefs(prefs):
    result = {}
    for user in prefs:
        for item in prefs[user]:
            result.setdefault(item, {})
            result[item][user] = prefs[user][item]
    return result


# Devuelve los n elementos mas similares con correlacion positiva.
def topMatches(prefs, person, n=3, similarity=sim_pearson):
    scores = [(similarity(prefs, person, other), other)
              for other in prefs if other != person]
    scores = [score for score in scores if score[0] > 0]
    scores.sort(reverse=True)
    return scores[:n]


# Calcula y almacena las similaridades positivas entre usuarios.
def compute_similarities(prefs):
    users = list(prefs)
    res = {user: {} for user in users}
    for i, user in enumerate(users):
        for other in users[i+1:]:
            sim = sim_pearson(prefs, user, other)
            if sim > 0:
                res[user][other] = sim
                res[other][user] = sim
    return res


# Carga todos los datos necesarios para los apartados d) y e).
def load_similarities():
    Prefs = {}

    for user, item, rating in Puntuacion.objects.values_list(
            'usuario_id', 'pelicula_id', 'puntuacion'):

        Prefs.setdefault(user, {})
        Prefs[user][item] = float(rating)

    ItemsPrefs = transformPrefs(Prefs)
    SimUsers = compute_similarities(Prefs)

    with shelve.open('dataRS.dat', flag='n') as shelf:
        shelf['Prefs'] = Prefs
        shelf['ItemsPrefs'] = ItemsPrefs
        shelf['SimUsers'] = SimUsers


# Devuelve las dos peliculas con mayor numero de puntuaciones y sus similares.
# Formato: [(titulo, numero_puntuaciones, [(titulo_similar, similaridad), ...]), ...]
def most_rated_movies():
    with shelve.open('dataRS.dat') as shelf:
        ItemsPrefs = shelf['ItemsPrefs']

    most_rated = sorted(ItemsPrefs, key=lambda item: (-len(ItemsPrefs[item]), item))[:2]
    titles = dict(Pelicula.objects.values_list('idPelicula', 'titulo'))
    res = []
    for item in most_rated:
        scores = topMatches(ItemsPrefs, item)
        similar = [(titles[other], sim) for sim, other in scores]
        res.append((titles[item], len(ItemsPrefs[item]), similar))
    return res


# Recomienda los dos usuarios que probablemente mejor valorarian la pelicula.
# Se usa filtrado colaborativo basado en USUARIOS, no en peliculas.
# Formato: [(idUsuario, puntuacion_estimada), ...]
def recommend_users(item):
    with shelve.open('dataRS.dat') as shelf:
        Prefs = shelf['Prefs']
        ItemsPrefs = shelf['ItemsPrefs']
        SimUsers = shelf['SimUsers']

    ratings = ItemsPrefs.get(item, {})
    res = []
    for user in Prefs:
        if item in Prefs[user]:
            continue  # No recomendar a usuarios que ya la han puntuado.

        total = 0
        simSum = 0
        for other in ratings:
            sim = SimUsers[user].get(other, 0)
            if sim > 0:
                total += ratings[other] * sim
                simSum += sim

        if simSum > 0:
            res.append((user, total / simSum))

    res.sort(key=lambda x: (-x[1], x[0]))
    return res[:2]