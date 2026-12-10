
import math
import re
import unicodedata
from collections import Counter


def normalizar(texto):
    """Pasa el texto a minúsculas y elimina tildes y puntuación."""
    texto = str(texto).lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )
    return re.findall(r"\w+", texto)


def calcular_tf(texto):
    """
    Calcula la frecuencia de cada palabra.
    TF = frecuencia de la palabra / total de palabras.
    """
    palabras = normalizar(texto)

    if not palabras:
        return {}

    frecuencias = Counter(palabras)
    total_palabras = len(palabras)

    tf = {}

    for palabra, frecuencia in frecuencias.items():
        tf[palabra] = frecuencia / total_palabras

    return tf


def calcular_idf(documentos):
    """
    Calcula el IDF de cada palabra.
    IDF = log(N / número de documentos que contienen la palabra).
    """
    total_documentos = len(documentos)
    frecuencia_documentos = {}

    for texto in documentos.values():
        palabras = set(normalizar(texto))

        for palabra in palabras:
            frecuencia_documentos[palabra] = (
                frecuencia_documentos.get(palabra, 0) + 1
            )

    idf = {}

    for palabra, frecuencia in frecuencia_documentos.items():
        idf[palabra] = math.log(total_documentos / frecuencia)

    return idf


def calcular_tfidf(texto, idf):
    """Calcula el vector TF-IDF de un texto."""
    tf = calcular_tf(texto)
    tfidf = {}

    for palabra, frecuencia in tf.items():
        if palabra in idf:
            tfidf[palabra] = frecuencia * idf[palabra]

    return tfidf


def similitud_coseno(vector1, vector2):
    """Calcula la similitud del coseno entre dos vectores."""

    palabras_comunes = set(vector1.keys()).intersection(vector2.keys())

    producto_escalar = sum(
        vector1[p] * vector2[p] for p in palabras_comunes
    )

    norma1 = math.sqrt(sum(valor ** 2 for valor in vector1.values()))
    norma2 = math.sqrt(sum(valor ** 2 for valor in vector2.values()))

    if norma1 == 0 or norma2 == 0:
        return 0.0

    return producto_escalar / (norma1 * norma2)


def buscar_vectorial(consulta, documentos, top_k=None):
    """
    Busca documentos similares a una consulta.

    Devuelve una lista de tuplas:
        [(puntuacion, id_documento), ...]

    top_k permite limitar el número de resultados.
    """

    if not documentos:
        return []

    idf = calcular_idf(documentos)

    vector_consulta = calcular_tfidf(consulta, idf)

    resultados = []

    for id_documento, texto in documentos.items():
        vector_documento = calcular_tfidf(texto, idf)

        similitud = similitud_coseno(
            vector_consulta,
            vector_documento
        )

        resultados.append((similitud, id_documento))

    resultados.sort(reverse=True)

    if top_k is not None:
        resultados = resultados[:top_k]

    return resultados
