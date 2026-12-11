#encoding:utf-8
from math import sqrt
import shelve
from main.models import Pelicula, Puntuacion

# Returns the Pearson correlation coefficient for p1 and p2
def sim_pearson(prefs, p1, p2):
    # Get the list of mutually rated items
    si = {}
    for item in prefs[p1]: 
        if item in prefs[p2]: si[item] = 1

    # if they are no ratings in common, return 0
    if len(si) == 0: return 0

    # Sum calculations
    n = len(si)

    # Sums of all the preferences
    sum1 = sum([prefs[p1][it] for it in si])
    sum2 = sum([prefs[p2][it] for it in si])

    # Sums of the squares
    sum1Sq = sum([pow(prefs[p1][it], 2) for it in si])
    sum2Sq = sum([pow(prefs[p2][it], 2) for it in si])	

    # Sum of the products
    pSum = sum([prefs[p1][it] * prefs[p2][it] for it in si])

    # Calculate r (Pearson score)
    num = pSum - (sum1 * sum2 / n)
    den = sqrt((sum1Sq - pow(sum1, 2) / n) * (sum2Sq - pow(sum2, 2) / n))
    if den == 0: return 0

    r = num / den

    return r

def transformPrefs(prefs):
    result = {}
    for user in prefs:
        for item in prefs[user]:
            result.setdefault(item, {})
            result[item][user] = prefs[user][item]
    return result

def topMatches(prefs, person, n=3, similarity=sim_pearson):
    scores = [(similarity(prefs, person, other), other)
              for other in prefs if other != person]
    scores = [score for score in scores if score[0] > 0]
    scores.sort(reverse=True)
    return scores[:n]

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

def most_rated_movies():
    with shelve.open('dataRS.dat') as shelf:
        ItemsPrefs = shelf['ItemsPrefs']
    titles = dict(Pelicula.objects.values_list('idPelicula', 'titulo'))
    most_rated = sorted(ItemsPrefs, key=lambda item: (-len(ItemsPrefs[item]), item))[:2]
    res = []
    for item in most_rated:
        scores = topMatches(ItemsPrefs, item)
        similar = []
        for sim, other in scores:
            if other in titles:
                similar.append((titles[other], sim))
        if item in titles:
            res.append((titles[item], len(ItemsPrefs[item]), similar))
    return res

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
        similitud = 0
        for other in ratings:
            sim = SimUsers[user].get(other, 0)
            if sim > 0:
                total += ratings[other] * sim
                similitud += sim
        if similitud > 0:
            res.append((user, total / similitud))
    res.sort(key=lambda x: (-x[1], x[0]))
    return res[:2]