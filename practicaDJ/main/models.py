from django.db import models

# encoding:utf-8

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator, StepValueValidator


class Usuario(models.Model):
    idUsuario = models.IntegerField(primary_key=True)

    def __str__(self):
        return str(self.idUsuario)
    class Meta:
        ordering = ('idUsuario',)

class Genero(models.Model):
    idGenero = models.AutoField(primary_key=True)
    nombre = models.TextField(verbose_name='Género', unique=True)

    def __str__(self):
        return self.nombre
    class Meta:
        ordering = ('nombre',)

class Pelicula(models.Model):
    idPelicula = models.IntegerField(primary_key=True)
    titulo = models.TextField(verbose_name='Título')
    director = models.TextField(verbose_name='Director', blank=True, null=True)
    idIMDB = models.CharField(
        max_length=20,
        verbose_name='ID de IMDB',
        unique=True,
        blank=True,
        null=True
    )

    generos = models.ManyToManyField(Genero, related_name='peliculas')

    puntuaciones = models.ManyToManyField(
        Usuario,
        through='Puntuacion',
        related_name='peliculas_puntuadas'
    )

    def __str__(self):
        return self.titulo
    class Meta:
        ordering = ('titulo',)


class Puntuacion(models.Model):
    PUNTUACIONES = (
        (10, '10'),
        (15, '15'),
        (20, '20'),
        (25, '25'),
        (30, '30'),
        (35, '35'),
        (40, '40'),
        (45, '45'),
        (50, '50')
    )

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='puntuaciones'
    )

    pelicula = models.ForeignKey(
        Pelicula,
        on_delete=models.CASCADE,
        related_name='puntuaciones_usuario'
    )

    puntuacion = models.IntegerField(
        verbose_name='Puntuación',
        choices=PUNTUACIONES,
        validators=[MinValueValidator(10), MaxValueValidator(50), StepValueValidator(5)]
    )

    def __str__(self):
        return str(self.puntuacion)
    class Meta:
        ordering = ('pelicula', 'usuario')
        constraints = [
            models.UniqueConstraint(
                fields=['usuario', 'pelicula'],
                name='una_puntuacion_por_usuario_pelicula'
            )
        ]
