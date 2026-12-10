
import re
import unicodedata


def normalizar(texto):
    """Pasa a minúsculas y elimina tildes y signos de puntuación."""
    texto = str(texto).lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )
    return re.findall(r"\w+", texto)


def crear_indice(documentos):
    """
    Crea un índice invertido.

    documentos = {
        1: "Titanic pelicula romantica",
        2: "Avatar ciencia ficcion"
    }
    """
    indice = {}

    for id_documento, texto in documentos.items():
        palabras = normalizar(texto)

        for palabra in palabras:
            if palabra not in indice:
                indice[palabra] = set()

            indice[palabra].add(id_documento)

    return indice


def buscar(palabra, indice):
    """Busca una palabra en el índice."""
    palabra = normalizar(palabra)

    if not palabra:
        return set()

    return indice.get(palabra[0], set()).copy()


def AND(resultado1, resultado2):
    """Devuelve los documentos que aparecen en ambos conjuntos."""
    return resultado1.intersection(resultado2)


def OR(resultado1, resultado2):
    """Devuelve los documentos que aparecen en cualquiera de los conjuntos."""
    return resultado1.union(resultado2)


def NOT(resultado, todos_documentos):
    """Devuelve los documentos que no aparecen en el resultado."""
    return todos_documentos.difference(resultado)


def buscar_booleano(consulta, indice, documentos):
    """
    Ejecuta consultas con AND, OR, NOT y paréntesis.

    Ejemplos:
        pelicula AND romantica
        ciencia OR aventura
        NOT terror
        (accion OR aventura) AND superheroes
    """

    todos_documentos = set(documentos.keys())

    tokens = re.findall(r"\(|\)|[^\W\d_]+", consulta.lower(), re.UNICODE)

    posicion = 0

    def analizar_or():
        resultado = analizar_and()

        while hay_token("OR"):
            avanzar()
            otro = analizar_and()
            resultado = OR(resultado, otro)

        return resultado

    def analizar_and():
        resultado = analizar_not()

        while hay_token("AND"):
            avanzar()
            otro = analizar_not()
            resultado = AND(resultado, otro)

        return resultado

    def analizar_not():
        if hay_token("NOT"):
            avanzar()
            resultado = analizar_not()
            return NOT(resultado, todos_documentos)

        return analizar_primario()

    def analizar_primario():
        if hay_token("("):
            avanzar()
            resultado = analizar_or()

            if not hay_token(")"):
                raise ValueError("Falta un paréntesis de cierre")

            avanzar()
            return resultado

        if posicion >= len(tokens):
            raise ValueError("La consulta está incompleta")

        palabra = avanzar()

        if palabra in ("AND", "OR", "NOT", ")"):
            raise ValueError("Consulta booleana incorrecta")

        return buscar(palabra, indice)

    def hay_token(token):
        return posicion < len(tokens) and tokens[posicion] == token

    def avanzar():
        nonlocal posicion
        token = tokens[posicion]
        posicion += 1
        return token

    if not tokens:
        return set()

    resultado = analizar_or()

    if posicion != len(tokens):
        raise ValueError("Consulta booleana incorrecta")

    return resultado