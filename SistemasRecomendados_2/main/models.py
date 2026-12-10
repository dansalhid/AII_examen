from django.db import models
from datetime import datetime
from django.core.validators import MinValueValidator, MaxValueValidator
# Create your models here.


class Usuario(models.Model):
    idUsuario = models.IntegerField(primary_key=True)

    artistas = models.ManyToManyField('Artista', through='UsuarioArtista',related_name='usuarios')

    def __str__(self):
        return str(self.idUsuario)

    class Meta:
        ordering = ('idUsuario',)

class Etiqueta(models.Model):
    idTag = models.IntegerField(primary_key=True)
    tagValue = models.TextField(verbose_name='Etiqueta')

    def __str__(self):
        return self.tagValue

    class Meta:
        ordering = ('tagValue',)

class Artista(models.Model):
    idArtista = models.IntegerField(primary_key=True)
    nombre = models.TextField(verbose_name='Nombre')
    url = models.URLField(verbose_name='URL', max_length=500, blank=True, null=True)
    pictureUrl = models.URLField(verbose_name='URL de la imagen', max_length=500, blank=True, null=True
    )

    etiquetas = models.ManyToManyField('Etiqueta', through='UsuarioEtiquetaArtista', related_name='artistas')

    def __str__(self):
        return self.nombre

    class Meta:
        ordering = ('nombre',)


class UsuarioArtista(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='escuchas')
    artista = models.ForeignKey(Artista, on_delete=models.CASCADE, related_name='escuchas_usuario')
    tiempoEscucha = models.PositiveBigIntegerField(verbose_name='Número de escuchas')

    def __str__(self):
        return f'{self.usuario_id} - {self.artista_id}: {self.tiempoEscucha}'

    class Meta:
        ordering = ('-tiempoEscucha',)
        constraints = [
            models.UniqueConstraint(
                fields=['usuario', 'artista'],
                name='un_usuario_por_artista'
            )
        ]

class UsuarioEtiquetaArtista(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='etiquetas_asignadas')
    artista = models.ForeignKey(Artista, on_delete=models.CASCADE, related_name='etiquetas_asignadas')
    etiqueta = models.ForeignKey(Etiqueta, on_delete=models.CASCADE, related_name='asignaciones')

    dia = models.PositiveSmallIntegerField(verbose_name='Día', validators=[MinValueValidator(1), MaxValueValidator(31)])
    mes = models.PositiveSmallIntegerField(verbose_name='Mes', validators=[MinValueValidator(1), MaxValueValidator(12)])
    año = models.PositiveSmallIntegerField(verbose_name='Año')

    def __str__(self):
        return f'{self.usuario_id} - {self.artista_id} - {self.etiqueta_id}'

    class Meta:
        ordering = ('artista', 'etiqueta')