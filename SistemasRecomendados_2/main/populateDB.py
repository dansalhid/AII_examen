from main.models import Usuario, Artista, Etiqueta, UsuarioArtista, UsuarioEtiquetaArtista
import os

path = "data"


def populate():
    limpiarDatos()
    populateUsers()
    populateTags()
    populateArtists()
    populateUserArtists()
    populateUserTaggedArtists()


def limpiarDatos():
    print("Deleting previous data...")

    UsuarioArtista.objects.all().delete()
    UsuarioEtiquetaArtista.objects.all().delete()

    Usuario.objects.all().delete()
    Artista.objects.all().delete()
    Etiqueta.objects.all().delete()

    print("Previous data deleted.")
    print("---------------------------------------------------------")


def populateArtists():
    print("Loading artists...")

    lista = []

    fileobj = open(os.path.join(path, "artists.dat"), "r", encoding="utf-8-sig")
    next(fileobj)

    for line in fileobj.readlines():
        rip = line.strip().split('\t')
        if len(rip) != 4:
            continue

        artista = Artista(idArtista=int(rip[0]), nombre=rip[1], url=rip[2], pictureUrl=rip[3])
        lista.append(artista)
    fileobj.close()
    Artista.objects.bulk_create(lista)

    print("Artists inserted: " + str(Artista.objects.count()))
    print("---------------------------------------------------------")


def populateTags():
    print("Loading tags...")

    lista = []

    fileobj = open(os.path.join(path, "tags.dat"), "r", encoding="latin-1")
    next(fileobj)
    for line in fileobj.readlines():
        rip = line.strip().split('\t')
        if len(rip) != 2:
            continue

        etiqueta = Etiqueta(idTag=int(rip[0]), tagValue=rip[1])
        lista.append(etiqueta)

    fileobj.close()
    Etiqueta.objects.bulk_create(lista)

    print("Tags inserted: " + str(Etiqueta.objects.count()))
    print("---------------------------------------------------------")


def populateUsers():
    print("Loading users...")

    usuarios = set()

    fileobj = open(os.path.join(path, "user_artists.dat"), "r", encoding="utf-8-sig")
    next(fileobj)

    for line in fileobj.readlines():
        rip = line.strip().split('\t')
        if len(rip) != 3:
            continue
        usuarios.add(int(rip[0]))

    fileobj.close()

    fileobj = open(os.path.join(path, "user_taggedartists.dat"), "r", encoding="utf-8-sig")
    next(fileobj)

    for line in fileobj.readlines():
        rip = line.strip().split('\t')
        if len(rip) != 6:
            continue
        usuarios.add(int(rip[0]))

    fileobj.close()

    lista = []

    for idUsuario in usuarios:
        lista.append(Usuario(idUsuario=idUsuario))

    Usuario.objects.bulk_create(lista)

    print("Users inserted: " + str(Usuario.objects.count()))
    print("---------------------------------------------------------")


def populateUserArtists():
    print("Loading user artists...")

    lista = []

    usuarios = set(Usuario.objects.values_list('idUsuario', flat=True))
    artistas = set(Artista.objects.values_list('idArtista', flat=True))

    fileobj = open(os.path.join(path, "user_artists.dat"), "r", encoding="utf-8-sig")
    next(fileobj)

    for line in fileobj.readlines():
        rip = line.strip().split('\t')

        if len(rip) != 3:
            continue

        usuario_id = int(rip[0])
        artista_id = int(rip[1])

        if usuario_id not in usuarios or artista_id not in artistas:
            continue

        relacion = UsuarioArtista(
            usuario_id=usuario_id,
            artista_id=artista_id,
            tiempoEscucha=int(rip[2])
        )

        lista.append(relacion)

    fileobj.close()

    UsuarioArtista.objects.bulk_create(lista, batch_size=5000)

    print("User artists inserted:", UsuarioArtista.objects.count())
    print("---------------------------------------------------------")


def populateUserTaggedArtists():
    print("Loading user tagged artists...")

    lista = []
    usuarios = set(Usuario.objects.values_list('idUsuario', flat=True))
    artistas = set(Artista.objects.values_list('idArtista', flat=True))
    etiquetas = set(Etiqueta.objects.values_list('idTag', flat=True))

    fileobj = open(os.path.join(path, "user_taggedartists.dat"), "r", encoding="utf-8-sig")
    next(fileobj)

    for line in fileobj.readlines():
        rip = line.strip().split('\t')
        if len(rip) != 6:
            continue
        
        usuario_id = int(rip[0])
        artista_id = int(rip[1])
        etiqueta_id = int(rip[2])

        if (usuario_id not in usuarios or
        artista_id not in artistas or
        etiqueta_id not in etiquetas):
            continue

        relacion = UsuarioEtiquetaArtista(usuario_id=int(rip[0]), artista_id=int(rip[1]), etiqueta_id=int(rip[2]), dia=int(rip[3]), mes=int(rip[4]), año=int(rip[5]))

        lista.append(relacion)

    fileobj.close()
    UsuarioEtiquetaArtista.objects.bulk_create(lista, batch_size=5000)

    print("User tagged artists inserted: " + str(UsuarioEtiquetaArtista.objects.count()))
    print("---------------------------------------------------------")